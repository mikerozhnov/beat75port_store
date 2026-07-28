#!/bin/bash

cd ~/beat75port_store

source venv/bin/activate

python -m app.main

echo ""
echo "Bot stopped. Press Enter to close..."
read
