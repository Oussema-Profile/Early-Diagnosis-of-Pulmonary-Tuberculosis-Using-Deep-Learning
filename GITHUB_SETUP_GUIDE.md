# GitHub Setup Guide for PFA Project

## Part 1: Create a Private GitHub Repository

### Step 1: Go to GitHub and Create Repo
1. Go to https://github.com/new
2. Sign in with your GitHub account (create one if needed at https://github.com/signup)
3. Fill in the form:
   - **Repository name**: `PFA` (or any name you prefer)
   - **Description**: `AI-powered TB chest X-ray detection system with Vue.js frontend and FastAPI backend`
   - **Visibility**: Select `Private` ✓
   - **Initialize this repository with**: 
     - [ ] Add a README file (uncheck - we have one)
     - [ ] Add .gitignore (uncheck - we'll create one)
     - [ ] Choose a license (optional)
4. Click **Create repository**
5. Copy the HTTPS URL (e.g., `https://github.com/YOUR_USERNAME/PFA.git`)

---

## Part 2: Initialize Git and Push Your Project

### Step 2: Open Terminal in Your Project
```powershell
cd C:\Users\Admin\PFA
```

### Step 3: Initialize Git Repository
```powershell
git init
```

### Step 4: Create .gitignore File
Create a new file `.gitignore` in your project root with:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
.venv
venv/
ENV/
env/
.env

# Node
node_modules/
npm-debug.log
dist/

# IDE
.vscode/
.idea/
*.swp
*.swo

# ML Model (optional - comment out if you want to include)
backend/model/model.pth

# Uploads
uploads/
backend/uploads/

# Database
*.db
patient.db
```

### Step 5: Add All Files to Git
```powershell
git add .
```

### Step 6: Create Initial Commit
```powershell
git commit -m "Initial commit: PFA - TB detection system with Vue.js and FastAPI"
```

### Step 7: Add Remote Repository
Replace `YOUR_USERNAME` and `REPO_NAME` with your actual GitHub username and repository name:
```powershell
git remote add origin https://github.com/YOUR_USERNAME/PFA.git
```

### Step 8: Push to GitHub
```powershell
git branch -M main
git push -u origin main
```

If prompted for credentials:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (see Step 9 below)

---

## Step 9: Create GitHub Personal Access Token (PAT)

If git asks for password, use a Personal Access Token instead:

1. Go to https://github.com/settings/tokens
2. Click **Generate new token** → **Generate new token (classic)**
3. Fill in:
   - **Note**: `PFA Project Access`
   - **Expiration**: `90 days` or `No expiration`
   - **Scopes**: Check `repo` (full control of private repositories)
4. Click **Generate token**
5. **Copy the token** (you won't see it again)
6. When git asks for password, paste this token

---

## Part 3: Add Collaborators to Your Repository

### Step 10: Add Team Members with Access
1. Go to your repository: `https://github.com/YOUR_USERNAME/PFA`
2. Click **Settings** (top right)
3. Click **Collaborators** (left sidebar)
4. Click **Add people**
5. Enter their GitHub username or email
6. Select permission level:
   - **Pull**: Can view and pull only
   - **Triage**: Can manage issues/PRs without pushing
   - **Push**: Can push code (recommended for team members)
   - **Admin**: Full control
7. Click **Add collaborator**

---

## Part 4: For Collaborators - How to Clone and Run

### For Someone with Access:

#### Step 1: Clone the Repository
```powershell
git clone https://github.com/YOUR_USERNAME/PFA.git
cd PFA
```

#### Step 2: Set Up Python Backend
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

#### Step 3: Download ML Model
The `model.pth` file (if not in repo) should be placed at:
```
backend/model/model.pth
```
(You can share it via email or upload separately)

#### Step 4: Set Up Frontend (Node.js)
```powershell
npm install
```

#### Step 5: Run the Application

**Terminal 1 - Start Backend (FastAPI)**:
```powershell
cd backend
.\\..\venv\Scripts\Activate.ps1
python main.py
```
Backend will run at: `http://localhost:8000`

**Terminal 2 - Start Frontend (Vue.js)**:
```powershell
npm run dev
```
Frontend will run at: `http://localhost:5173`

#### Step 6: Access the Application
- Open browser to `http://localhost:5173`
- Upload a chest X-ray image
- See the TB detection result

---

## Part 5: After Initial Push - Regular Updates

### When You Make Changes:
```powershell
git add .
git commit -m "Describe your changes"
git push
```

### When You Pull Updates from Others:
```powershell
git pull origin main
```

---

## Verification Checklist

✓ Private repository created  
✓ Local git initialized  
✓ Files added and committed  
✓ Remote origin added  
✓ First push completed  
✓ Collaborators invited with access  
✓ Collaborators can clone  
✓ Collaborators can install dependencies  
✓ Collaborators can run frontend and backend  
✓ Application works at localhost  

---

## Troubleshooting

**Q: Authentication failed when pushing?**  
A: Use Personal Access Token instead of password. Generate one at https://github.com/settings/tokens

**Q: "fatal: not a git repository"?**  
A: Make sure you're in the PFA directory and ran `git init`

**Q: How do I update the repository with new changes?**  
A: Use `git add .`, `git commit -m "message"`, `git push`

**Q: Collaborator can't see the repository?**  
A: Make sure they were added in Settings → Collaborators and they accepted the invitation

**Q: Model file is too large?**  
A: Use Git LFS (Large File Storage) for files >100MB, or share separately
