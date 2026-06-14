#!/usr/bin/env bash

# Polaris Forge - 3D Point Sampler CLI
# Generates high-density randomized point clouds for celestial bodies
# Exports to .bin format for the Polaris web engine

# Define colors for output
PINK='\033[38;2;255;51;102m'
TEAL='\033[38;2;0;255;204m'
DIM_TEAL='\033[38;2;0;100;100m'
NC='\033[0m' # No Color
BOLD='\033[1m'

clear
echo -e "${TEAL}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${TEAL}║ ${PINK}${BOLD}P O L A R I S   F O R G E${NC}                                  ${TEAL}║${NC}"
echo -e "${TEAL}║ ${DIM_TEAL}v2.0 // POINT CLOUD GENERATOR CLI${NC}                          ${TEAL}║${NC}"
echo -e "${TEAL}╠════════════════════════════════════════════════════════════╣${NC}"
echo -e "${TEAL}║ ${NC}SYSTEM STATUS: ${PINK}ONLINE${NC}                                      ${TEAL}║${NC}"
echo -e "${TEAL}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Setup environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${DIM_TEAL}[SYS] INIT VIRTUAL ENVIRONMENT...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    echo -e "${DIM_TEAL}[SYS] INSTALLING DEPENDENCIES...${NC}"
    pip install -r requirements.txt > /dev/null 2>&1
else
    source venv/bin/activate
fi

echo -e "${TEAL}[?] CONFIGURATION PROTOCOL INITIATED${NC}"
echo -e "${DIM_TEAL}──────────────────────────────────────────────────────────────${NC}"

# Prompt for inputs
echo -ne "${PINK}» ${NC}TARGET MESH PATH [dir/file/blank=test]: ${TEAL}"
read input_path
echo -ne "${NC}"

echo -ne "${PINK}» ${NC}OUTPUT DESTINATION [default: output.bin]: ${TEAL}"
read output_path
echo -ne "${NC}"

echo -ne "${PINK}» ${NC}PARTICLE COUNT [default: 100000]: ${TEAL}"
read num_points
num_points=${num_points:-100000}
echo -ne "${NC}"

echo -ne "${PINK}» ${NC}SURFACE SAMPLING RATIO [0.0 - 1.0, default: 0.8]: ${TEAL}"
read surface_ratio
surface_ratio=${surface_ratio:-0.8}
echo -ne "${NC}"

echo -e "${DIM_TEAL}──────────────────────────────────────────────────────────────${NC}"
echo -e "${PINK}[!] INITIATING FORGE SEQUENCE...${NC}\n"

if [ -z "$input_path" ]; then
    venv/bin/python main.py --output "$output_path" --num_points "$num_points" --surface_ratio "$surface_ratio"
else
    venv/bin/python main.py --input "$input_path" --output "$output_path" --num_points "$num_points" --surface_ratio "$surface_ratio"
fi

if [ $? -eq 0 ]; then
    echo -e "\n${TEAL}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${TEAL}║ ${PINK}FORGE COMPLETE!${NC}                                            ${TEAL}║${NC}"
    echo -e "${TEAL}╚════════════════════════════════════════════════════════════╝${NC}\n"
else
    echo -e "\n${PINK}[!] CRITICAL FAILURE IN FORGE PIPELINE.${NC}\n"
fi
