#!/usr/bin/env python3
"""
Create a simple API key for the demo and save it to api_keys.json in the project root.
This is intentionally simple (file-backed) for demo/presentation use only.
"""
import secrets
import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(__file__))
API_KEYS_FILE = os.path.join(ROOT, 'api_keys.json')

def load_keys():
    try:
        with open(API_KEYS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def save_keys(d):
    with open(API_KEYS_FILE, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2)

def create_key(owner='demo'):
    token = secrets.token_urlsafe(32)
    keys = load_keys()
    keys[token] = {
        'owner': owner,
        'created_at': datetime.utcnow().isoformat() + 'Z'
    }
    save_keys(keys)
    return token

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--owner', default='demo', help='Owner name for the key')
    args = parser.parse_args()

    key = create_key(args.owner)
    print('Created API key:')
    print(key)
    print('\nSaved to', API_KEYS_FILE)
