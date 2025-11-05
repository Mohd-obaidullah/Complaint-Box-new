# GitHub Setup Guide

Follow these steps to push your project to GitHub:

## Step 1: Install Git (if not installed)

1. Download Git from: https://git-scm.com/download/win
2. Install it using the default settings
3. Restart your terminal/PowerShell after installation

## Step 2: Verify Git Installation

Open PowerShell and run:
```powershell
git --version
```

## Step 3: Configure Git (if first time)

```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## Step 4: Initialize Git Repository

Navigate to your project directory and run:
```powershell
cd "C:\Users\obaid\OneDrive\Desktop\new"
git init
```

## Step 5: Add All Files to Git

```powershell
git add .
```

## Step 6: Create Initial Commit

```powershell
git commit -m "Initial commit: Flask complaint management system"
```

## Step 7: Create GitHub Repository

1. Go to https://github.com
2. Click the "+" icon in the top right
3. Select "New repository"
4. Name your repository (e.g., "complaint-management-system")
5. Choose Public or Private
6. **DO NOT** initialize with README, .gitignore, or license (you already have these)
7. Click "Create repository"

## Step 8: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these (replace YOUR_USERNAME and REPO_NAME):

```powershell
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

## Alternative: Using GitHub CLI (easier method)

If you prefer, you can use GitHub CLI:

1. Install GitHub CLI: https://cli.github.com/
2. Login: `gh auth login`
3. Create and push:
```powershell
gh repo create REPO_NAME --public --source=. --remote=origin --push
```

---

## Quick Command Summary

Once Git is installed, run these commands in order:

```powershell
# Navigate to project
cd "C:\Users\obaid\OneDrive\Desktop\new"

# Initialize git
git init

# Add files
git add .

# Commit
git commit -m "Initial commit: Flask complaint management system"

# Add remote (replace with your GitHub repo URL)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Notes

- Your `.gitignore` is already configured to exclude:
  - `venv/` folder
  - `__pycache__/` folders
  - `database.db` file
  - `uploads/` folder
  - Other temporary files

- Make sure you have a GitHub account before starting
- If you encounter authentication issues, GitHub may prompt you to use a Personal Access Token instead of password

