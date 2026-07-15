import matplotlib
matplotlib.use('Agg') # Thread-safe non-GUI backend execution
import matplotlib.pyplot as plt
import io
import base64

class AnalyticsEngine:
    @staticmethod
    def generate_weekly_performance_chart(days, performance_hours):
        """Generates premium translucent base64 performance curve analytics vector charts."""
        plt.figure(figsize=(7, 3.5))
        plt.style.use('dark_background')
        
        # Configure plotting canvas color attributes
        fig = plt.gcf()
        fig.patch.set_facecolor('none')
        ax = plt.gca()
        ax.set_facecolor('none')
        
        # Plot data arrays
        plt.plot(days, performance_hours, color='#06b6d4', marker='o', linewidth=3, markersize=6)
        plt.fill_between(days, performance_hours, color='#06b6d4', alpha=0.15)
        
        # Style layout boundaries and structural accents using clean native tuples
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color((1, 1, 1, 0.1))   # Fixes the ValueError: Uses an explicit (R, G, B, Alpha) tuple
        ax.spines['bottom'].set_color((1, 1, 1, 0.1)) # Fixes the ValueError: Uses an explicit (R, G, B, Alpha) tuple
        ax.tick_params(colors='#94a3b8', labelsize=9)
        ax.grid(True, linestyle='--', alpha=0.05)
        
        # Write output block arrays down into local memory streams
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', transparent=True, dpi=120)
        img_buffer.seek(0)
        base64_encoded_chart = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        plt.close()
        
        return f"data:image/png;base64,{base64_encoded_chart}"

    @staticmethod
    def generate_subject_distribution_pie(subject_labels, ratios):
        """Generates dynamic topic focus ratio breakdown charts."""
        if not subject_labels:
            subject_labels = ['No Data Available']
            ratios = [100]

        plt.figure(figsize=(4, 4))
        plt.style.use('dark_background')
        
        fig = plt.gcf()
        fig.patch.set_facecolor('none')
        ax = plt.gca()
        ax.set_facecolor('none')
        
        premium_palette = ['#00f2fe', '#9d4edd', '#3b82f6', '#ff007f', '#39ff14']
        colors_list = premium_palette[:len(subject_labels)] if len(subject_labels) <= len(premium_palette) else premium_palette * 2
        
        wedges, texts, autotexts = plt.pie(
            ratios, labels=subject_labels, colors=colors_list, autopct='%1.0f%%', 
            startangle=140, pctdistance=0.75, textprops=dict(color="#f8fafc", size=9),
            wedgeprops=dict(width=0.4, edgecolor=(1, 1, 1, 0.05), linewidth=1) # Donut chart border format fix
        )
        
        for autotext in autotexts:
            autotext.set_fontsize(8)
            autotext.set_weight('bold')
            
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight', transparent=True, dpi=120)
        img_buffer.seek(0)
        base64_encoded_chart = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        plt.close()
        
        return f"data:image/png;base64,{base64_encoded_chart}"