#!/usr/bin/env python3
"""
MiniReflectionGenerator - Cross-platform startup script
Usage: python start.py
"""

import os
import sys
import subprocess
import platform
import time
import socket


def check_port(port):
    """Check if a port is in use."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex(('127.0.0.1', port)) == 0


def kill_port(port):
    """Kill process on a specific port."""
    system = platform.system()
    try:
        if system == 'Windows':
            # Windows: use netstat + taskkill
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True
            )
            for line in result.stdout.splitlines():
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[-1]
                        subprocess.run(['taskkill', '/PID', pid, '/F'],
                                     capture_output=True)
                        print(f'  Killed PID {pid} on port {port}')
        else:
            # Linux/Mac: use lsof + kill
            result = subprocess.run(
                ['lsof', '-ti', f':{port}'],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    subprocess.run(['kill', '-9', pid], capture_output=True)
                    print(f'  Killed PID {pid} on port {port}')
    except Exception as e:
        print(f'  Warning: Could not kill process on port {port}: {e}')


def start_backend(project_root):
    """Start backend server."""
    print('[2/3] Starting backend on port 8011...')
    
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    
    kwargs = {
        'cwd': project_root,
        'env': env,
        'stdout': subprocess.DEVNULL,
        'stderr': subprocess.DEVNULL,
    }
    
    if platform.system() == 'Windows':
        kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
    
    subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'backend.main:app',
         '--host', '0.0.0.0', '--port', '8011', '--reload'],
        **kwargs
    )
    print('  Backend started.')


def start_frontend(project_root):
    """Start frontend dev server."""
    print('[3/3] Starting frontend on port 5183...')
    
    frontend_dir = os.path.join(project_root, 'frontend')
    env = os.environ.copy()
    
    kwargs = {
        'cwd': frontend_dir,
        'env': env,
        'stdout': subprocess.DEVNULL,
        'stderr': subprocess.DEVNULL,
    }
    
    if platform.system() == 'Windows':
        kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
        # Windows: use cmd /c to run npm
        subprocess.Popen(['cmd', '/c', 'npm', 'run', 'dev'], **kwargs)
    else:
        # Linux/Mac: use npm directly
        subprocess.Popen(['npm', 'run', 'dev'], **kwargs)
    
    print('  Frontend started.')


def main():
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    print('=' * 60)
    print('  MiniReflectionGenerator - Startup Script')
    print('=' * 60)
    print()
    print('[Project Info]')
    print('  Frontend: React + Vite        (port 5183)')
    print('  Backend:  FastAPI (Python)    (port 8011)')
    print()
    print('[Environment Variables]')
    print('  File: backend/.env')
    print('    OPENAI_API_KEY=sk-your-api-key-here')
    print()
    print('[Models - hardcoded fallback chain]')
    print('  1. qwen-plus            2. qwen-long')
    print('  3. qwen-vl-plus         4. qwen-flash')
    print('  5. deepseek-v3.1        6. qwen3.6-max-preview')
    print('  7. qwen-plus-latest')
    print('  Auto-tries next model if current one fails.')
    print()
    print('=' * 60)
    print()
    
    # Check .env
    env_file = os.path.join(project_root, 'backend', '.env')
    if not os.path.exists(env_file):
        print('[ERROR] backend/.env not found!')
        print('        Create it with: OPENAI_API_KEY=sk-your-key')
        input('Press Enter to exit...')
        sys.exit(1)
    
    # Install frontend deps if missing
    node_modules = os.path.join(project_root, 'frontend', 'node_modules')
    if not os.path.exists(node_modules):
        print('[INFO] Installing frontend dependencies...')
        frontend_dir = os.path.join(project_root, 'frontend')
        subprocess.run(['npm', 'install'], cwd=frontend_dir)
        print()
    
    # Kill existing processes
    print('[1/3] Clearing ports 8011 and 5183...')
    kill_port(8011)
    kill_port(5183)
    print('  Done.')
    print()
    
    # Start services
    start_backend(project_root)
    print()
    start_frontend(project_root)
    print()
    
    # Wait a bit for services to start
    print('Waiting for services to start...')
    time.sleep(3)
    
    print()
    print('=' * 60)
    print('  All services launched!')
    print()
    print('  Frontend:  http://localhost:5183')
    print('  Backend:   http://localhost:8011/docs')
    print()
    print('  This window will close in 5 seconds.')
    print('  To stop services, kill python/node processes.')
    print('=' * 60)
    print()
    
    time.sleep(5)


if __name__ == '__main__':
    main()