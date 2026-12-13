#!/usr/bin/env python3
"""
Complete Smell Platform Integration
One-command setup and execution
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Run a shell command and report status."""
    print(f"\n{'='*70}")
    print(f"▶ {description}")
    print(f"{'='*70}")
    
    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0


def check_files():
    """Check if all required files exist."""
    print(f"\n{'='*70}")
    print("Checking required files...")
    print(f"{'='*70}\n")
    
    required_files = [
        'build_models.py',
        'predict.py',
        'sensor_monitor.py',
        'get_chat_id.py',
        'test_data_ordered.csv',
        'smell_data/measurements.pkl',
        'models/random_forest.pkl',
    ]
    
    missing = []
    for file in required_files:
        exists = Path(file).exists()
        status = "✓" if exists else "✗"
        print(f"{status} {file}")
        if not exists:
            missing.append(file)
    
    return len(missing) == 0, missing


def main():
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                  SMELL PLATFORM INTEGRATION SETUP                  ║
╚════════════════════════════════════════════════════════════════════╝
    """)
    
    # Check files
    all_ok, missing = check_files()
    
    if not all_ok:
        print(f"\n✗ Missing files: {missing}")
        print("Please ensure you've run:")
        print("  1. python build_models.py")
        print("  2. python predict.py --csv test_data_ordered.csv")
        sys.exit(1)
    
    print(f"\n✓ All required files found!")
    
    # Menu
    print(f"\n{'='*70}")
    print("What would you like to do?")
    print(f"{'='*70}\n")
    
    print("1. Get Telegram Chat ID (required first)")
    print("2. Test predictions without notifications")
    print("3. Run real-time monitoring with Telegram")
    print("4. Train new models from scratch")
    print("5. View documentation")
    print("6. Exit")
    
    choice = input("\nEnter your choice (1-6): ").strip()
    
    if choice == '1':
        run_command('python get_chat_id.py', 'Getting Telegram Chat ID')
    
    elif choice == '2':
        max_samples = input("Max samples to process (default 50): ").strip() or "50"
        cmd = f"python sensor_monitor.py --csv test_data_ordered.csv --max-samples {max_samples} --no-notify"
        run_command(cmd, "Testing predictions (no notifications)")
    
    elif choice == '3':
        bot_token = os.environ.get('TELEGRAM_BOT_TOKEN') or input("Enter your bot token: ").strip()
        chat_id = input("Enter your Chat ID (from step 1): ").strip()
        max_samples = input("Max samples to process (default 100): ").strip() or "100"
        confidence = input("Confidence threshold 0-1 (default 0.6): ").strip() or "0.6"
        
        cmd = (f"python sensor_monitor.py "
               f"--csv test_data_ordered.csv "
               f"--bot-token '{bot_token}' "
               f"--chat-id '{chat_id}' "
               f"--max-samples {max_samples} "
               f"--confidence {confidence}")
        
        run_command(cmd, "Running real-time monitoring")
    
    elif choice == '4':
        run_command('python build_models.py', 'Training ML models')
    
    elif choice == '5':
        docs = [
            ('QUICK_START.md', 'Quick Start Guide'),
            ('ML_SETUP.md', 'Model Training Guide'),
            ('SENSOR_MONITORING.md', 'Monitoring Details'),
        ]
        
        print("\nDocumentation files:\n")
        for i, (file, desc) in enumerate(docs, 1):
            exists = "✓" if Path(file).exists() else "✗"
            print(f"{i}. {exists} {file:30s} - {desc}")
        
        choice = input("\nOpen which file (1-3)? ").strip()
        if choice in ['1', '2', '3']:
            file = docs[int(choice)-1][0]
            run_command(f"cat {file} | less", f"Reading {file}")
    
    elif choice == '6':
        print("\nGoodbye!")
        sys.exit(0)
    
    else:
        print("Invalid choice!")
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
