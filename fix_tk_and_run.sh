#!/bin/zsh
echo "🚀 Fixing Tkinter + Python setup for BookCircle GUI..."

# ------------------ Remove broken aliases ------------------
echo "🧹 Cleaning up old python aliases..."
sed -i '' '/alias python/d' ~/.zshrc ~/.zprofile ~/.zshenv ~/.bashrc ~/.bash_profile 2>/dev/null

# ------------------ Correct environment paths ------------------
echo "🔧 Setting up Tkinter + Python 3.14 environment paths..."
{
  echo 'export PATH="/opt/homebrew/opt/python@3.14/bin:$PATH"'
  echo 'export TK_LIBRARY="/opt/homebrew/opt/tcl-tk/lib/tk9.0"'
  echo 'export TCL_LIBRARY="/opt/homebrew/opt/tcl-tk/lib/tcl9.0"'
  echo 'export LDFLAGS="-L/opt/homebrew/opt/tcl-tk/lib"'
  echo 'export CPPFLAGS="-I/opt/homebrew/opt/tcl-tk/include"'
} >> ~/.zshrc

source ~/.zshrc

# ------------------ Recreate venv ------------------
echo "🐍 Creating a new virtual environment with Python 3.14..."
rm -rf venv
/opt/homebrew/bin/python3.14 -m venv venv
source venv/bin/activate

# ------------------ Install dependencies ------------------
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install mysql-connector-python

# ------------------ Verify Python + Tk ------------------
echo "🔍 Checking Python and Tkinter..."
python --version
which python
python -m tkinter || { echo "❌ Tkinter still not working. Check brew install python-tk@3.14"; exit 1; }

# ------------------ Run your GUI ------------------
echo "🎨 Launching BookCircle GUI..."
python app.py
