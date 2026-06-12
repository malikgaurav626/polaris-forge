#!/usr/bin/env bash

# Astra Forge - 3D Point Sampler CLI

# Colors for UI
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

echo -e "${MAGENTA}=======================================${NC}"
echo -e "${CYAN}        Astra Forge - Point Sampler    ${NC}"
echo -e "${MAGENTA}=======================================${NC}"

# Setup environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}[*] Virtual environment not found. Creating one...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    echo -e "${YELLOW}[*] Installing dependencies...${NC}"
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

echo -e "\n${GREEN}Please provide the following configurations (Press ENTER to use defaults):${NC}\n"

# Prompt for inputs
read -p "Input 3D Model Path or Directory [Leave blank to generate a test sphere]: " input_path
read -p "Output Binary Path or Directory [default: output.bin or output_bins]: " output_path

read -p "Total number of points [default: 100000]: " num_points
num_points=${num_points:-100000}

read -p "Surface sampling ratio (0.0 to 1.0) [default: 0.8]: " surface_ratio
surface_ratio=${surface_ratio:-0.8}

echo -e "\n${MAGENTA}=======================================${NC}"
echo -e "${CYAN}Forging Particles...${NC}"
echo -e "${MAGENTA}=======================================${NC}\n"

if [ -z "$input_path" ]; then
    venv/bin/python main.py --output "$output_path" --num_points "$num_points" --surface_ratio "$surface_ratio"
else
    venv/bin/python main.py --input "$input_path" --output "$output_path" --num_points "$num_points" --surface_ratio "$surface_ratio"
fi

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}[+] Success! Output saved to: ${output_path}${NC}"
else
    echo -e "\n${RED}[!] Pipeline encountered an error.${NC}"
fi
