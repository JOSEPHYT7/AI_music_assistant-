# 🐍 Python Installation & Configuration Guide

## 🎯 **Step-by-Step Python Installation**

### **Step 1: Download Python 3.11+**

1. **Go to Python Official Website**:
   - Visit: https://www.python.org/downloads/
   - Click "Download Python 3.11.x" or "Download Python 3.12.x"
   - Choose the latest stable version

2. **Download Options**:
   - **Windows x86-64 executable installer** (Recommended)
   - **Windows x86-64 embeddable package** (Alternative)

### **Step 2: Install Python**

1. **Run the Installer**:
   - Double-click the downloaded `.exe` file
   - **IMPORTANT**: Check "Add Python to PATH" at the bottom
   - Click "Install Now"

2. **Installation Options**:
   - ✅ **Add Python to PATH** (CRITICAL!)
   - ✅ **Install for all users** (Recommended)
   - ✅ **Create shortcuts** (Optional)

3. **Complete Installation**:
   - Wait for installation to finish
   - Click "Close" when done

### **Step 3: Verify Installation**

Open Command Prompt and test:

```bash
# Test Python
python --version
# Should show: Python 3.11.x or 3.12.x

# Test pip
pip --version
# Should show: pip 23.x.x

# Test Python launcher
py --version
# Should show: Python 3.11.x or 3.12.x
```

### **Step 4: Configure Environment (If Needed)**

If Python is not found, add to PATH manually:

1. **Open System Properties**:
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Click "Environment Variables"

2. **Edit PATH**:
   - Find "Path" in System Variables
   - Click "Edit"
   - Add these paths:
     - `C:\Python311\`
     - `C:\Python311\Scripts\`
     - `C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\`
     - `C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\Scripts\`

3. **Restart Command Prompt**:
   - Close and reopen Command Prompt
   - Test: `python --version`

## 🚀 **Quick Installation Commands**

### **Option 1: Microsoft Store (Easiest)**
```bash
# Open Microsoft Store and search for "Python 3.11"
# Install the official Python package
```

### **Option 2: Chocolatey (If you have it)**
```bash
# Install via Chocolatey
choco install python311

# Or with pip
choco install python --version=3.11.0
```

### **Option 3: Winget (Windows Package Manager)**
```bash
# Install via winget
winget install Python.Python.3.11
```

## 🔧 **Post-Installation Setup**

### **1. Upgrade pip**
```bash
python -m pip install --upgrade pip
```

### **2. Install Virtual Environment**
```bash
pip install virtualenv
```

### **3. Create Project Virtual Environment**
```bash
cd "D:\AI Music Assistan\Backend"
python -m venv venv
```

### **4. Activate Virtual Environment**
```bash
# Windows Command Prompt
venv\Scripts\activate

# PowerShell
venv\Scripts\Activate.ps1

# Git Bash
source venv/Scripts/activate
```

### **5. Install Backend Dependencies**
```bash
# Activate virtual environment first
pip install -r requirements.txt
```

## 🧪 **Test Python Installation**

### **Basic Test**
```bash
python -c "print('Python is working!')"
```

### **Import Test**
```bash
python -c "import sys; print(f'Python {sys.version}')"
```

### **Package Test**
```bash
python -c "import fastapi; print('FastAPI available')"
```

## 🚨 **Troubleshooting**

### **Problem: "Python not found"**
**Solution:**
1. Check if Python is in PATH: `echo %PATH%`
2. Add Python to PATH manually
3. Restart Command Prompt
4. Try `py` instead of `python`

### **Problem: "pip not found"**
**Solution:**
```bash
# Reinstall pip
python -m ensurepip --upgrade
```

### **Problem: "Permission denied"**
**Solution:**
```bash
# Run as Administrator
# Or use user installation
pip install --user package_name
```

### **Problem: "Virtual environment not working"**
**Solution:**
```bash
# Recreate virtual environment
rmdir /s venv
python -m venv venv
venv\Scripts\activate
```

## ✅ **Verification Checklist**

- [ ] Python 3.11+ installed
- [ ] Python added to PATH
- [ ] pip working
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Backend server starts

## 🎯 **Next Steps After Installation**

1. **Test Python**: `python --version`
2. **Create Virtual Environment**: `python -m venv venv`
3. **Activate Environment**: `venv\Scripts\activate`
4. **Install Dependencies**: `pip install -r requirements.txt`
5. **Start Backend**: `python simple_server.py`

## 📞 **Need Help?**

If you encounter issues:
1. Check Python installation: `python --version`
2. Check PATH: `echo %PATH%`
3. Try Python launcher: `py --version`
4. Restart Command Prompt
5. Run as Administrator if needed
