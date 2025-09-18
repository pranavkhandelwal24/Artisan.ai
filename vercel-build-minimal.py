#!/usr/bin/env python3
"""
Minimal Vercel build script that creates a stripped-down version of the app
for deployment.
"""
import os
import shutil
import sys
from pathlib import Path

# Configuration
REQUIRED_FILES = [
    # Core application files
    'app/__init__.py',
    'app/api/__init__.py',
    'app/api/routes.py',
    'app/auth/__init__.py',
    'app/auth/routes.py',
    'app/models.py',
    'app/utils.py',
    'config.py',
    'api/index.py',
    
    # Templates
    'templates/**/*.html',
    
    # Static files
    'app/static/**/*',
    'static/**/*',
]

# Essential Python packages
ESSENTIAL_PACKAGES = [
    'Flask==2.3.3',
    'Werkzeug==2.3.7',
    'gunicorn==21.2.0',
    'python-dotenv==1.0.0',
    'firebase-admin==6.2.0',
    'google-cloud-firestore==2.11.1',
    'google-generativeai==0.3.2',
    'Flask-SQLAlchemy==3.1.1',
    'Flask-Login==0.6.2',
    'Flask-Cors==4.0.0',
    'PyJWT==2.8.0',
    'requests==2.31.0',
    'python-dateutil==2.8.2',
    'pytz==2023.3.post1',
    'gevent==23.7.0',
    'greenlet==2.0.2',
    'sentry-sdk[flask]==1.34.0'
]

def create_minimal_deployment():
    """Create a minimal deployment directory with only the necessary files."""
    print("🚀 Creating minimal deployment...")
    
    # Create deployment directory
    deploy_dir = Path('vercel-deploy')
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    deploy_dir.mkdir()
    
    # Copy required files
    print("📂 Copying required files...")
    for pattern in REQUIRED_FILES:
        if '**' in pattern:
            # Handle glob patterns
            base_dir = pattern.split('/**')[0]
            dest_dir = deploy_dir / base_dir
            dest_dir.mkdir(parents=True, exist_ok=True)
            
            for src_file in Path('.').glob(pattern):
                if src_file.is_file():
                    rel_path = src_file.relative_to('.')
                    dest_path = deploy_dir / rel_path
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dest_path)
        else:
            # Handle single files
            src_path = Path(pattern)
            if src_path.exists():
                dest_path = deploy_dir / pattern
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest_path)
    
    # Create minimal requirements file
    print("📝 Creating minimal requirements file...")
    with open(deploy_dir / 'requirements-vercel.txt', 'w') as f:
        f.write('\n'.join(ESSENTIAL_PACKAGES))
    
    # Create a minimal vercel.json
    print("⚙️  Creating minimal vercel.json...")
    vercel_config = {
        "version": 2,
        "builds": [
            {
                "src": "api/index.py",
                "use": "@vercel/python",
                "config": {
                    "maxLambdaSize": "50mb"
                }
            },
            {
                "src": "app/static/**",
                "use": "@vercel/static"
            },
            {
                "src": "static/**",
                "use": "@vercel/static"
            }
        ],
        "rewrites": [
            { "source": "/static/(.*)", "destination": "/app/static/$1" },
            { "source": "/static/(.*)", "destination": "/static/$1" },
            { "source": "/(.*)", "destination": "/api" }
        ],
        "env": {
            "FLASK_APP": "app.py",
            "FLASK_ENV": "production",
            "PYTHONUNBUFFERED": "true",
            "PYTHONPATH": "/var/task:/var/task/app"
        }
    }
    
    with open(deploy_dir / 'vercel.json', 'w') as f:
        import json
        json.dump(vercel_config, f, indent=2)
    
    print(f"✅ Minimal deployment created at: {deploy_dir}")
    print("\nNext steps:")
    print(f"1. cd {deploy_dir}")
    print("2. vercel --prod")
    print("\nThis will deploy only the minimal required files to Vercel.")

if __name__ == "__main__":
    create_minimal_deployment()
