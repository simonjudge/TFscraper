import csv
import time
import re
import random
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

journals = {
    # Augmentative Communication & Assistive Technology
    "Augmentative and Alternative Communication": "iaac20",
    "Assistive Technology": "uaty20",
    "Disability and Rehabilitation: Assistive Technology": "iidt20",

    # General Rehabilitation & Disability Studies
    "Disability and Rehabilitation": "idre20",
    "Disability & Society": "cdso20",
    "Brain Injury": "ibij20",
    "Developmental Neurorehabilitation": "ipdr20",
    "Neuropsychological Rehabilitation": "pnrh20",
    "International Journal of Disability, Development and Education": "cijd20",
    "Journal of Intellectual & Developmental Disability": "cjid20",

    # Speech-Language Pathology, Audiology & Communication Disorders
    "International Journal of Speech-Language Pathology": "iasl20",
    "Clinical Linguistics & Phonetics": "iclp20",
    "Aphasiology": "paph20",
    "International Journal of Audiology": "iija20",
    "Logopedics Phoniatrics Vocology": "ilog20",
    "Speech, Language and Hearing": "yslh20",

    # Physical Therapy, Biomechanics & Motor Control
    "Physiotherapy Theory and Practice": "iptp20",
    "European Journal of Physiotherapy": "iejp20",
    "Journal of Motor Behavior": "vjmb20",
    "Somatosensory & Motor Research": "ismr20",
    "Computer Methods in Biomechanics and Biomedical Engineering": "gcmb20",

    # Occupational Therapy
    "Physical & Occupational Therapy In Pediatrics": "ipop20",
    "Physical & Occupational Therapy In Geriatrics": "ipog20",
    "Occupational Therapy In Health Care": "iohc20",
    "Occupational Therapy in Mental Health": "womh20",
    "Journal of Occupational Therapy, Schools, & Early Intervention": "wjot20",

    # Applied Neuropsychology & Behavioral Health
    "Applied Neuropsychology: Adult": "hapn21",
    "Applied Neuropsychology: Child": "hapc20",
    "Journal of Mental Health": "ijmh20",

    # Interprofessional Care, Allied Health & Human Factors
    "Journal of Interprofessional Care": "ijic20",
    "Medical Teacher": "imte20",
    "Ergonomics": "terg20"
}

def main():
    # Updated CSV header structure
    results = [
        (
            "Journal Name", 
            "Impact Factor",
            "Submission to First Decision (Days)", 
            "Submission to First Post-Review Decision (Days)", 
            "Acceptance to Online Publication (Days)", 
            "Acceptance Rate (%)"
        )
    ]
    
    with sync_playwright() as p:
        browser_type = p.chromium
        
        # Persistent context to store cookies and reduce Cloudflare triggers
        context = browser_type.launch_persistent_context(
            user_data_dir="./playwright_user_data",
            headless=False,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 800},
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox"
            ]
        )
        
        page = context.pages[0] if context.pages else context.new_page()
        
        for name, code in journals.items():
            print(f"\nFetching metrics for: {name}...")
            url = f"https://www.tandfonline.com/journals/{code}/about-this-journal"
            
            try:
                page.goto(url, wait_until="domcontentloaded")
                
                # Cloudflare loop catcher
                while any(phrase in page.title() for phrase in ["Just a moment", "Cloudflare", "Attention Required"]):
                    print("  -> Cloudflare challenge detected! Please click the checkbox in the browser window.")
                    time.sleep(4) 
                
                # Wait up to 15 seconds for the metric section header to render
                try:
                    page.wait_for_selector('text="Speed/acceptance"', timeout=15000)
                except:
                    pass
                
                time.sleep(random.uniform(2, 4)) 
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                text = soup.get_text(separator=' ')
                
                # Initialize variables
                impact_factor = "N/A"
                first_decision = "N/A"
                post_review_decision = "N/A"
                online_publication = "N/A"
                acceptance_rate = "N/A"

                # 0. Matches: "Impact Factor: X.X"
                m_impact = re.search(r'(\d+.\d+).*\s+Impact\s+Factor', text)
                if m_impact:
                    impact_factor = m_impact.group(1)
                
                # 1. Matches: "X days avg. from submission to first decision"
                m_first = re.search(r'(\d+).*\s+submission\s+to\s+first\s+decision', text)
                if m_first:
                    first_decision = m_first.group(1)
                    
                # 2. Matches: "X days avg. from submission to first post-review decision"
                m_post = re.search(r'(\d+).*\s+submission\s+to\s+first\s+post-review\s+decision', text)
                if m_post:
                    post_review_decision = m_post.group(1)
                    
                # 3. Matches: "X days avg. from acceptance to online publication"
                m_online = re.search(r'(\d+).*\s+acceptance\s+to\s+online\s+publication', text)
                if m_online:
                    online_publication = m_online.group(1)
                    
                # 4. Matches: "X% acceptance rate"
                m_acc = re.search(r'(\d+)%\s+acceptance\s+rate', text)
                if m_acc:
                    acceptance_rate = m_acc.group(1)
                        
                results.append((name, impact_factor, first_decision, post_review_decision, online_publication, acceptance_rate))
                print(f"  -> Impact Factor: {impact_factor} | First Decision: {first_decision} | Post-Review: {post_review_decision} | Pub: {online_publication} | Acc: {acceptance_rate}%")
                
            except Exception as e:
                print(f"Error fetching {code}: {e}")
                
        context.close()
        
    with open('tf_rehab_journal_metrics_full.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(results)
        
    print("\nData extraction complete. Saved to tf_rehab_journal_metrics_full.csv")

if __name__ == "__main__":
    main()