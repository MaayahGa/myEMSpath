import anthropic
import csv
import time
from pathlib import Path

# Replace with your actual API key
API_KEY = ""

STATES = [
    'Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 
    'Connecticut', 'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 
    'Illinois', 'Indiana', 'Iowa', 'Kansas', 'Kentucky', 'Louisiana', 
    'Maine', 'Maryland', 'Massachusetts', 'Michigan', 'Minnesota', 
    'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 
    'New Hampshire', 'New Jersey', 'New Mexico', 'New York', 
    'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma', 'Oregon', 
    'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota', 
    'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 
    'West Virginia', 'Wisconsin', 'Wyoming'
]

JOBS = [
    'Disaster response members',
    'Forest ranger',
    'FBI',
    'Sheriff deputy',
    'SWAT',
    'Police officer',
    'Wildland firefighter',
    'Corrections officer',
    'Lifeguard',
    'Structural Firefighter',
    'EMT',
    'Paramedic',
    'ER Tech'
]

REQUIREMENT_TYPES = [
    'Certifications',
    'Work experience',
    'Qualifications',
    'Schools/Programs'
]

def ask_claude(client, prompt):
    """Send a prompt to Claude and get response"""
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = ""
        for block in message.content:
            if hasattr(block, 'text'):
                response_text += block.text
        
        return response_text
    except Exception as e:
        print(f"    Error: {e}")
        return ""

def parse_response(response_text, job, req_type, level):
    """Parse Claude's response into CSV rows"""
    rows = []
    
    lines = response_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
        
        # Remove bullet points, numbers, etc.
        line = line.lstrip('- * • 0123456789. ')
        
        # Skip if too short
        if len(line) < 3:
            continue
        
        # Split on colon to get name and description
        if ':' in line:
            parts = line.split(':', 1)
            name = parts[0].strip()
            description = parts[1].strip()
        else:
            name = line
            description = ""
        
        # Map requirement type to CSV type
        if req_type == 'Certifications':
            csv_type = 'certification'
        elif req_type == 'Schools/Programs':
            csv_type = 'program'
        elif req_type == 'Work experience':
            csv_type = 'experience'
        else:
            csv_type = 'qualification'
        
        # Create row
        row = {
            'Position': job,
            'Type': csv_type,
            'Requirement (Name)': name,
            'Requirement Level': level,
            'Description (optional)': description
        }
        rows.append(row)
    
    return rows

def research_job(client, job, state, output_dir):
    """Research all requirements for one job in one state"""
    print(f"\n{'='*60}")
    print(f"Researching: {job} in {state}")
    print(f"{'='*60}")
    
    all_rows = []
    
    # Loop through each requirement type
    for req_type in REQUIREMENT_TYPES:
        # Get required items
        print(f"  Getting required {req_type}...")
        prompt = f"List only all the required {req_type} to become a qualified {job} in {state}. Provide a clear list with each item on a new line. If helpful, add a brief description after a colon."
        
        response = ask_claude(client, prompt)
        if response:
            rows = parse_response(response, job, req_type, 'required')
            all_rows.extend(rows)
            print(f"    Found {len(rows)} required items")
        
        time.sleep(1)
        
        # Get suggested items
        print(f"  Getting suggested {req_type}...")
        prompt = f"List only all the suggested {req_type} (other than required) that are recommended for {job} in {state}. Provide a clear list with each item on a new line. If helpful, add a brief description after a colon."
        
        response = ask_claude(client, prompt)
        if response:
            rows = parse_response(response, job, req_type, 'highly_recommended')
            all_rows.extend(rows)
            print(f"    Found {len(rows)} suggested items")
        
        time.sleep(1)
    
    # Save to CSV
    if all_rows:
        filename = f"{state}_{job.replace(' ', '_')}.csv"
        filepath = output_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'Position',
                'Type',
                'Requirement (Name)',
                'Requirement Level',
                'Description (optional)'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_rows)
        
        print(f"\n  SUCCESS: Saved {len(all_rows)} total requirements to {filename}")
        return True
    else:
        print(f"\n  WARNING: No data collected")
        return False

def main():
    print("Career Pathway CSV Generator")
    print("="*60)
    
    # Setup
    client = anthropic.Anthropic(api_key=API_KEY)
    output_dir = Path.home() / "Desktop" / "myemsPath"
    output_dir.mkdir(exist_ok=True)
    
    total_files = len(STATES) * len(JOBS)
    completed = 0
    
    print(f"Will generate {total_files} CSV files")
    print(f"Output folder: {output_dir.absolute()}")
    print(f"\nStarting...\n")
    
    start_time = time.time()
    
    # Loop through each state or choose to do one state at a time
    for state in ['California']:
        print(f"\n\n{'#'*60}")
        print(f"# STATE: {state}")
        print(f"{'#'*60}")
        
        for job in JOBS:
            research_job(client, job, state, output_dir)
            completed += 1
            
            progress = (completed / total_files) * 100
            print(f"\nOVERALL PROGRESS: {completed}/{total_files} ({progress:.1f}%)")
            
            if completed < total_files:
                time.sleep(2)
    
    elapsed = (time.time() - start_time) / 60
    print(f"\n\n{'='*60}")
    print("COMPLETE!")
    print(f"{'='*60}")
    print(f"Generated {completed} CSV files")
    print(f"Location: {output_dir.absolute()}")
    print(f"Time taken: {elapsed:.1f} minutes")

if __name__ == "__main__":
    main()