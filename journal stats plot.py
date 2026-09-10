import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Journals to highlight across all outputs
TARGETS = [
    "Augmentative and Alternative Communication", 
    "Disability and Rehabilitation: Assistive Technology"
]

def load_and_clean_data(filename):
    """Loads the CSV and converts numeric columns properly."""
    df = pd.read_csv(filename)
    numeric_cols = [
        'Impact Factor',
        'Submission to First Decision (Days)',
        'Submission to First Post-Review Decision (Days)',
        'Acceptance to Online Publication (Days)',
        'Acceptance Rate (%)'
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

def print_ranked_tables(df):
    """Prints a distinct, rank-sorted table for every metric."""
    metrics = [
        ('Submission to First Decision (Days)', True, 'Days'),        # Ascending (Fastest = 1)
        ('Submission to First Post-Review Decision (Days)', True, 'Days'), # Ascending
        ('Acceptance to Online Publication (Days)', True, 'Days'),    # Ascending
        ('Impact Factor', False, ''),                                 # Descending (Highest = 1)
        ('Acceptance Rate (%)', False, '%')                           # Descending (Highest = 1)
    ]
    
    for metric, asc, unit in metrics:
        df_sorted = df.dropna(subset=[metric]).sort_values(by=metric, ascending=asc).reset_index(drop=True)
        
        print(f"\n{'='*90}")
        print(f" RANKING: {metric}")
        print(f"{'='*90}")
        print(f"{'Rank':<5} | {'Journal Name':<65} | {'Value':<10}")
        print("-" * 90)
        
        for i, row in df_sorted.iterrows():
            name = row['Journal Name'] + ' ' + str(row['Impact Factor'])
            val = row[metric]
            
            # Add an asterisk and uppercase for highlighted journals in the console
            if row['Journal Name'] in TARGETS:
                display_name = f"*** {name.upper()} ***"
            else:
                display_name = name
                
            # Truncate if it's exceptionally long to keep table clean
            display_name = display_name[:63] + ".." if len(display_name) > 65 else display_name
            
            print(f"#{i+1:<4} | {display_name:<65} | {val:.0f} {unit}")
    print("\n")

def plot_acceptance_rankings(df):
    """Horizontal bar chart ranking journals by Acceptance Rate with inside-bar labels."""
    df_sorted = df.dropna(subset=['Acceptance Rate (%)']).sort_values(by='Acceptance Rate (%)', ascending=False).reset_index(drop=True)
    
    # Using 'num' allows us to name the window and open multiple simultaneously
    fig, ax = plt.subplots(figsize=(12, 9), num='Rankings - Acceptance Rate')
    sns.barplot(x='Acceptance Rate (%)', y=df_sorted['Journal Name'] + ' ' + df_sorted['Impact Factor'].astype(str), data=df_sorted, palette='viridis', ax=ax)
    
    ax.set_title('Journal Rankings: Acceptance Rate (Highest to Lowest)', fontsize=14, pad=15)
    ax.set_xlabel('Acceptance Rate (%)', fontweight='bold')
    ax.set_ylabel('')
    
    # Highlight specific journal labels on the Y-axis
    for label in ax.get_yticklabels():
        if label.get_text().split(' ')[0]+' '+label.get_text().split(' ')[1] in [t.split(' ')[0]+' '+t.split(' ')[1] for t in TARGETS]:
            label.set_fontweight('bold')
            label.set_color('firebrick')
            
    # Add Rank and Value inside the bars
    x_offset = ax.get_xlim()[1] * 0.01  # Dynamically place text 1% from the left edge
    for i, row in df_sorted.iterrows():
        val = row['Acceptance Rate (%)']
        rank = i + 1
        ax.text(x_offset, i, f"#{rank} ({val:.0f}%)", color='white', va='center', fontweight='bold')

    plt.tight_layout()
    plt.savefig('ranking_acceptance_rate.png', dpi=300)

def plot_speed_rankings(df):
    """Horizontal bar chart ranking journals by Post-Review Speed with inside-bar labels."""
    df_sorted = df.dropna(subset=['Submission to First Post-Review Decision (Days)']).sort_values(
        by='Submission to First Post-Review Decision (Days)', ascending=True).reset_index(drop=True)
    
    fig, ax = plt.subplots(figsize=(12, 9), num='Rankings - Post-Review Speed')
    sns.barplot(x='Submission to First Post-Review Decision (Days)', y=df_sorted['Journal Name'] + ' ' + df_sorted['Impact Factor'].astype(str), data=df_sorted, palette='coolwarm', ax=ax)
    
    ax.set_title('Journal Rankings: Time to First Post-Review Decision (Fastest at Top)', fontsize=14, pad=15)
    ax.set_xlabel('Days', fontweight='bold')
    ax.set_ylabel('')
    
    # Highlight specific journal labels on the Y-axis
    for label in ax.get_yticklabels():
        if label.get_text().split(' ')[0]+' '+label.get_text().split(' ')[1] in [t.split(' ')[0]+' '+t.split(' ')[1] for t in TARGETS]:
            label.set_fontweight('bold')
            label.set_color('firebrick')
            
    # Add Rank and Value inside the bars
    x_offset = ax.get_xlim()[1] * 0.01
    for i, row in df_sorted.iterrows():
        val = row['Submission to First Post-Review Decision (Days)']
        rank = i + 1
        ax.text(x_offset, i, f"#{rank} ({val:.0f} days)", color='white', va='center', fontweight='bold')

    plt.tight_layout()
    plt.savefig('ranking_post_review_speed.png', dpi=300)

def plot_sweet_spot_scatter1(df):
    """Scatter plot identifying optimal journals, highlighting targets."""
    df_plot = df.dropna(subset=['Acceptance Rate (%)', 'Submission to First Decision (Days)']).copy()
    
    fig, ax = plt.subplots(figsize=(13, 9), num='First Decision Scatter Analysis')
    
    # Create base scatter
    sns.scatterplot(
        x='Acceptance Rate (%)', 
        y='Submission to First Decision (Days)', 
        data=df_plot,
        s=100, 
        color='steelblue',
        alpha=0.6,
        ax=ax
    )
    
    # Annotate points, applying distinct formatting for targets
    for i, row in df_plot.iterrows():
        name = row['Journal Name'] + ' ' + str(row['Impact Factor'])
        is_target = row['Journal Name'] in TARGETS      
         
        # Override styles if it's a target journal
        font_weight = 'bold' if is_target else 'normal'
        text_color = 'firebrick' if is_target else 'black'
        font_size = 10 if is_target else 8
        alpha_val = 1.0 if is_target else 0.7
        
        ax.text(
            row['Acceptance Rate (%)'] + 0.4, 
            row['Submission to First Decision (Days)'], 
            name, 
            fontsize=font_size,
            fontweight=font_weight,
            color=text_color,
            alpha=alpha_val
        )
        
        # Add a conspicuous marker for targets to make them pop out more
        if is_target:
            ax.scatter(
                row['Acceptance Rate (%)'], 
                row['Submission to First Decision (Days)'], 
                s=150, color='firebrick', edgecolors='black', zorder=5
            )
        
    # Draw quadrant median lines
    med_acc = df_plot['Acceptance Rate (%)'].median()
    med_speed = df_plot['Submission to First Decision (Days)'].median()
    
    ax.axvline(med_acc, color='grey', linestyle='--', alpha=0.5)
    ax.axhline(med_speed, color='grey', linestyle='--', alpha=0.5)
    
    # Quadrant Label
    ax.text(med_acc + 0.5, df_plot['Submission to First Decision (Days)'].min(), 
             'Target Zone\n(High Acc, Fast Wait)', color='forestgreen', fontweight='bold', alpha=0.8)
    
    ax.set_title('Acceptance Rate vs. First Decision Speed', fontsize=14, pad=15)
    ax.set_xlabel('Acceptance Rate (%)', fontweight='bold')
    ax.set_ylabel('Days to First Decision', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('scatter_sweet_spot.png', dpi=300)

def plot_sweet_spot_scatter2(df):
    """Scatter plot identifying optimal journals, highlighting targets."""
    df_plot = df.dropna(subset=['Acceptance Rate (%)', 'Submission to First Post-Review Decision (Days)']).copy()
    
    fig, ax = plt.subplots(figsize=(13, 9), num='Post Review Scatter Analysis')
    
    # Create base scatter
    sns.scatterplot(
        x='Acceptance Rate (%)', 
        y='Submission to First Post-Review Decision (Days)', 
        data=df_plot,
        s=100, 
        color='steelblue',
        alpha=0.6,
        ax=ax
    )
    
    # Annotate points, applying distinct formatting for targets
    for i, row in df_plot.iterrows():
        name = row['Journal Name'] + ' ' + str(row['Impact Factor'])
        is_target = row['Journal Name'] in TARGETS
        
        # Override styles if it's a target journal
        font_weight = 'bold' if is_target else 'normal'
        text_color = 'firebrick' if is_target else 'black'
        font_size = 10 if is_target else 8
        alpha_val = 1.0 if is_target else 0.7
        
        ax.text(
            row['Acceptance Rate (%)'] + 0.4, 
            row['Submission to First Post-Review Decision (Days)'], 
            name, 
            fontsize=font_size,
            fontweight=font_weight,
            color=text_color,
            alpha=alpha_val
        )
        
        # Add a conspicuous marker for targets to make them pop out more
        if is_target:
            ax.scatter(
                row['Acceptance Rate (%)'], 
                row['Submission to First Post-Review Decision (Days)'], 
                s=150, color='firebrick', edgecolors='black', zorder=5
            )
        
    # Draw quadrant median lines
    med_acc = df_plot['Acceptance Rate (%)'].median()
    med_speed = df_plot['Submission to First Post-Review Decision (Days)'].median()
    
    ax.axvline(med_acc, color='grey', linestyle='--', alpha=0.5)
    ax.axhline(med_speed, color='grey', linestyle='--', alpha=0.5)
    
    # Quadrant Label
    ax.text(med_acc + 0.5, df_plot['Submission to First Post-Review Decision (Days)'].min(), 
             'Target Zone\n(High Acc, Fast Wait)', color='forestgreen', fontweight='bold', alpha=0.8)
    
    ax.set_title('Acceptance Rate vs. Post-Review Speed', fontsize=14, pad=15)
    ax.set_xlabel('Acceptance Rate (%)', fontweight='bold')
    ax.set_ylabel('Days to First Post-Review Decision', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('scatter_sweet_spot.png', dpi=300)

def main():
    csv_file = 'tf_rehab_journal_metrics_full.csv'
    
    try:
        df = load_and_clean_data(csv_file)
        
        # 1. Print independent ranked tables to console
        print_ranked_tables(df)
        
        # 2. Build all plots locally in memory
        plot_acceptance_rankings(df)
        plot_speed_rankings(df)
        plot_sweet_spot_scatter1(df)
        plot_sweet_spot_scatter2(df)

        print("Opening charts in interactive windows. You can Alt-Tab between them.")
        print("Close the graphical windows to end the script.")
        
        # 3. Trigger all prepared matplotlib windows simultaneously
        plt.show()
        
    except FileNotFoundError:
        print(f"Error: Could not find '{csv_file}'. Please ensure the extraction script ran successfully first.")

if __name__ == "__main__":
    main()