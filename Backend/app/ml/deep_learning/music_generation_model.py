"""
Deep Learning Models for Music Generation
Using Transformers, LSTM, and GANs for advanced music generation
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from transformers import GPT2LMHeadModel, GPT2Tokenizer
from typing import List, Dict, Tuple, Optional
import json


class MusicTransformer(nn.Module):
    """
    Transformer-based model for music generation from lyrics
    """
    def __init__(self, vocab_size: int = 128, d_model: int = 512, nhead: int = 8, 
                 num_layers: int = 6, max_length: int = 1024):
        super(MusicTransformer, self).__init__()
        
        self.d_model = d_model
        self.max_length = max_length
        
        # Embedding layers
        self.lyrics_embedding = nn.Embedding(vocab_size, d_model)
        self.position_embedding = nn.Embedding(max_length, d_model)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model, 
            nhead=nhead, 
            dim_feedforward=2048,
            dropout=0.1,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output heads for different musical elements
        self.note_head = nn.Linear(d_model, 88)  # 88 piano keys
        self.chord_head = nn.Linear(d_model, 24)  # 24 major/minor chords
        self.duration_head = nn.Linear(d_model, 8)  # 8 duration types
        self.velocity_head = nn.Linear(d_model, 128)  # 128 velocity levels
        
        # Dropout
        self.dropout = nn.Dropout(0.1)
        
    def forward(self, lyrics_tokens: torch.Tensor, attention_mask: Optional[torch.Tensor] = None):
        """
        Forward pass for music generation
        
        Args:
            lyrics_tokens: Tokenized lyrics [batch_size, seq_len]
            attention_mask: Attention mask for padding
            
        Returns:
            Dictionary with generated musical elements
        """
        batch_size, seq_len = lyrics_tokens.shape
        
        # Create position indices
        positions = torch.arange(seq_len, device=lyrics_tokens.device).unsqueeze(0).expand(batch_size, -1)
        
        # Embeddings
        lyrics_emb = self.lyrics_embedding(lyrics_tokens)
        pos_emb = self.position_embedding(positions)
        
        # Combine embeddings
        x = lyrics_emb + pos_emb
        x = self.dropout(x)
        
        # Transformer encoding
        if attention_mask is not None:
            # Convert attention mask to transformer format
            attention_mask = attention_mask.float()
            attention_mask = attention_mask.masked_fill(attention_mask == 0, float('-inf'))
            attention_mask = attention_mask.masked_fill(attention_mask == 1, float(0.0))
        
        encoded = self.transformer(x, src_key_padding_mask=attention_mask)
        
        # Generate musical elements
        notes = self.note_head(encoded)
        chords = self.chord_head(encoded)
        durations = self.duration_head(encoded)
        velocities = self.velocity_head(encoded)
        
        return {
            'notes': F.softmax(notes, dim=-1),
            'chords': F.softmax(chords, dim=-1),
            'durations': F.softmax(durations, dim=-1),
            'velocities': F.softmax(velocities, dim=-1)
        }


class MusicLSTM(nn.Module):
    """
    LSTM-based model for sequential music generation
    """
    def __init__(self, input_size: int = 128, hidden_size: int = 512, 
                 num_layers: int = 3, dropout: float = 0.2):
        super(MusicLSTM, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True,
            bidirectional=True
        )
        
        # Output projections
        self.note_projection = nn.Linear(hidden_size * 2, 88)
        self.chord_projection = nn.Linear(hidden_size * 2, 24)
        self.tempo_projection = nn.Linear(hidden_size * 2, 1)
        
        # Dropout
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x: torch.Tensor, hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None):
        """
        Forward pass for LSTM music generation
        
        Args:
            x: Input sequence [batch_size, seq_len, input_size]
            hidden: Previous hidden state
            
        Returns:
            Generated music features and new hidden state
        """
        # LSTM forward pass
        lstm_out, hidden = self.lstm(x, hidden)
        lstm_out = self.dropout(lstm_out)
        
        # Generate musical features
        notes = self.note_projection(lstm_out)
        chords = self.chord_projection(lstm_out)
        tempo = self.tempo_projection(lstm_out)
        
        return {
            'notes': F.softmax(notes, dim=-1),
            'chords': F.softmax(chords, dim=-1),
            'tempo': torch.sigmoid(tempo) * 200 + 60,  # Tempo between 60-260 BPM
            'hidden': hidden
        }


class MusicGAN(nn.Module):
    """
    Generative Adversarial Network for music generation
    """
    def __init__(self, noise_dim: int = 100, music_dim: int = 128):
        super(MusicGAN, self).__init__()
        
        # Generator
        self.generator = nn.Sequential(
            nn.Linear(noise_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 512),
            nn.ReLU(),
            nn.Linear(512, 1024),
            nn.ReLU(),
            nn.Linear(1024, music_dim),
            nn.Tanh()
        )
        
        # Discriminator
        self.discriminator = nn.Sequential(
            nn.Linear(music_dim, 512),
            nn.LeakyReLU(0.2),
            nn.Linear(512, 256),
            nn.LeakyReLU(0.2),
            nn.Linear(256, 128),
            nn.LeakyReLU(0.2),
            nn.Linear(128, 1),
            nn.Sigmoid()
        )
        
    def generate(self, noise: torch.Tensor) -> torch.Tensor:
        """Generate music from noise"""
        return self.generator(noise)
    
    def discriminate(self, music: torch.Tensor) -> torch.Tensor:
        """Discriminate real vs generated music"""
        return self.discriminator(music)


class DeepMusicGenerator:
    """
    Main class for deep learning-based music generation
    """
    def __init__(self, model_type: str = "transformer", device: str = "cpu"):
        self.device = torch.device(device)
        self.model_type = model_type
        
        # Initialize model based on type
        if model_type == "transformer":
            self.model = MusicTransformer().to(self.device)
        elif model_type == "lstm":
            self.model = MusicLSTM().to(self.device)
        elif model_type == "gan":
            self.model = MusicGAN().to(self.device)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        # Load pre-trained weights if available
        self.load_pretrained_weights()
        
    def load_pretrained_weights(self):
        """Load pre-trained model weights"""
        try:
            # Try to load pre-trained weights
            if self.model_type == "transformer":
                # Load from Hugging Face or custom weights
                pass
            elif self.model_type == "lstm":
                # Load LSTM weights
                pass
            elif self.model_type == "gan":
                # Load GAN weights
                pass
        except Exception as e:
            print(f"Could not load pre-trained weights: {e}")
            print("Using randomly initialized weights")
    
    def generate_from_lyrics(self, lyrics: str, max_length: int = 100) -> Dict:
        """
        Generate music from lyrics using deep learning
        
        Args:
            lyrics: Input lyrics text
            max_length: Maximum sequence length
            
        Returns:
            Dictionary with generated musical elements
        """
        # Tokenize lyrics
        lyrics_tokens = self.tokenize_lyrics(lyrics)
        
        # Convert to tensor
        lyrics_tensor = torch.tensor(lyrics_tokens, device=self.device).unsqueeze(0)
        
        # Generate music
        with torch.no_grad():
            if self.model_type == "transformer":
                output = self.model(lyrics_tensor)
            elif self.model_type == "lstm":
                output = self.model(lyrics_tensor)
            elif self.model_type == "gan":
                noise = torch.randn(1, 100, device=self.device)
                generated_music = self.model.generate(noise)
                output = self.post_process_gan_output(generated_music)
        
        # Convert to musical notation
        return self.convert_to_musical_notation(output)
    
    def generate_from_audio(self, audio_features: np.ndarray) -> Dict:
        """
        Generate music from audio features using deep learning
        
        Args:
            audio_features: Extracted audio features
            
        Returns:
            Dictionary with generated musical elements
        """
        # Convert audio features to tensor
        audio_tensor = torch.tensor(audio_features, device=self.device).unsqueeze(0)
        
        # Generate music
        with torch.no_grad():
            if self.model_type == "lstm":
                output = self.model(audio_tensor)
            else:
                # For other models, use audio features as input
                output = self.model(audio_tensor)
        
        return self.convert_to_musical_notation(output)
    
    def tokenize_lyrics(self, lyrics: str) -> List[int]:
        """Tokenize lyrics text"""
        # Simple tokenization - in practice, use a proper tokenizer
        words = lyrics.lower().split()
        # Map words to integers (simplified)
        vocab = {word: i for i, word in enumerate(set(words))}
        return [vocab.get(word, 0) for word in words]
    
    def post_process_gan_output(self, generated_music: torch.Tensor) -> Dict:
        """Post-process GAN output"""
        # Convert GAN output to musical features
        return {
            'notes': generated_music[:, :88],
            'chords': generated_music[:, 88:112],
            'durations': generated_music[:, 112:120],
            'velocities': generated_music[:, 120:128]
        }
    
    def convert_to_musical_notation(self, model_output: Dict) -> Dict:
        """
        Convert model output to musical notation
        
        Args:
            model_output: Raw model output
            
        Returns:
            Dictionary with musical notation
        """
        # Extract notes
        notes_probs = model_output['notes'].cpu().numpy()
        notes = self.probs_to_notes(notes_probs[0])
        
        # Extract chords
        chords_probs = model_output['chords'].cpu().numpy()
        chords = self.probs_to_chords(chords_probs[0])
        
        # Extract tempo
        tempo = model_output.get('tempo', torch.tensor(120)).cpu().item()
        
        return {
            'notes': ' '.join(notes),
            'chords': ' - '.join(chords),
            'tempo': int(tempo),
            'key': 'C',  # Default key
            'time_signature': '4/4'
        }
    
    def probs_to_notes(self, note_probs: np.ndarray) -> List[str]:
        """Convert note probabilities to note names"""
        # Map MIDI note numbers to note names
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        octaves = [3, 4, 5, 6, 7]
        
        notes = []
        for i, prob in enumerate(note_probs):
            if prob > 0.1:  # Threshold for note selection
                note_idx = i % 12
                octave_idx = i // 12
                note_name = note_names[note_idx]
                octave = octaves[min(octave_idx, len(octaves) - 1)]
                notes.append(f"{note_name}{octave}")
        
        return notes[:8]  # Limit to 8 notes
    
    def probs_to_chords(self, chord_probs: np.ndarray) -> List[str]:
        """Convert chord probabilities to chord names"""
        chord_names = [
            'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B',
            'Cm', 'C#m', 'Dm', 'D#m', 'Em', 'Fm', 'F#m', 'Gm', 'G#m', 'Am', 'A#m', 'Bm'
        ]
        
        chords = []
        for i, prob in enumerate(chord_probs):
            if prob > 0.2:  # Threshold for chord selection
                chord_name = chord_names[i % len(chord_names)]
                chords.append(chord_name)
        
        return chords[:4]  # Limit to 4 chords
    
    def train(self, training_data: List[Dict], epochs: int = 100):
        """
        Train the deep learning model
        
        Args:
            training_data: List of training examples
            epochs: Number of training epochs
        """
        # This would implement the training loop
        # For now, just a placeholder
        print(f"Training {self.model_type} model for {epochs} epochs...")
        print("Training implementation would go here")
    
    def save_model(self, path: str):
        """Save trained model"""
        torch.save(self.model.state_dict(), path)
        print(f"Model saved to {path}")
    
    def load_model(self, path: str):
        """Load trained model"""
        self.model.load_state_dict(torch.load(path, map_location=self.device))
        print(f"Model loaded from {path}")
