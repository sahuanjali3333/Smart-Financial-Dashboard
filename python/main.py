from flask import Flask, render_template, request
import pandas as pd
import json

app = Flask(__name__)

def category_batao(text):
    text = str(text).lower()
    
    # 1. Yeh ek 'Smart Dictionary' hai. Isme humne ek hi baar me saare common words daal diye.
    categories = {
        'Food & Dining': ['zomato', 'swiggy', 'dairy', 'restaurant', 'cafe', 'baker', 'mcdonalds', 'kfc', 'food', 'hotel'],
        'Shopping': ['amazon', 'flipkart', 'myntra', 'ajio', 'reliance', 'mart', 'supermarket', 'store', 'retail'],
        'Transport': ['ola', 'uber', 'rapido', 'petrol', 'fuel', 'hpcl', 'bpcl', 'indian oil', 'irctc', 'ticket', 'metro'],
        'Bills & Subscriptions': ['jio', 'airtel', 'recharge', 'netflix', 'prime', 'electricity', 'water', 'gas', 'broadband', 'emi'],
        'Medical & Health': ['apollo', 'pharmacy', 'hospital', 'clinic', 'medplus', 'medical'],
        'Cash & ATM': ['atm', 'cash', 'withdraw']
    }
    
    # 2. Yeh chota sa loop automatically check karega ki transaction kahan fit hota hai
    for category, keywords in categories.items():
        # Agar dictionary ka koi bhi word bank ki entry me mil jaye, toh category bata do
        if any(keyword in text for keyword in keywords):
            return category
            
    # Agar kuch samajh na aaye, toh use 'Other' me daal do
    return 'Other Transfers'
@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')

@app.route('/', methods=['POST'])
def upload_file():
    file = request.files['file']
    
    if file:
        df = pd.read_csv(file)
        df['Category'] = df['Description'].apply(category_batao)
        
        # 1. DATE CLEANING & MONTH EXTRACTION (Naya Logic)
        df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
        df['Month'] = df['Date'].dt.strftime('%B %Y') # Format: 'April 2026'
        
        # Ek common function jo har mahine ka data taiyar karega
        def process_month_data(temp_df):
            total = int(temp_df['Amount'].sum())
            
            summary = temp_df.groupby('Category')['Amount'].sum().reset_index()
            result_table = summary.to_html(index=False, border=1)
            pretty_table = result_table.replace('<table border="1" class="dataframe">', '<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 16px;">').replace('<th>', '<th style="background-color: #3182ce; color: white; padding: 12px;">').replace('<td>', '<td style="padding: 12px; border-bottom: 1px solid #e2e8f0;">')

            chart_data = temp_df.groupby('Category')['Amount'].sum()
            labels = list(chart_data.index)
            values = [int(x) for x in chart_data.values]
            
            return {'total': total, 'table': pretty_table, 'labels': labels, 'values': values}

        # 2. SAARA DATA DICTIONARY ME SAVE KARNA
        dashboard_data = {}
        dashboard_data['All'] = process_month_data(df) # Pura Data
        
        months_list = df['Month'].dropna().unique()
        for m in months_list:
            dashboard_data[m] = process_month_data(df[df['Month'] == m]) # Har mahine ka data
            
        dashboard_data_json = json.dumps(dashboard_data)

        # 3. DROPDOWN (FILTER) OPTIONS BANANA
        options_html = '<option value="All">📊 Pura Data (All Months)</option>'
        for m in months_list:
            options_html += f'<option value="{m}">📅 {m}</option>'

        # Final HTML Code
        return f"""
        <div style="font-family: Arial, sans-serif; text-align: center; background-color: #f4f7f6; padding: 40px; min-height: 100vh;">
            <h1 style="color: #1a365d; margin-bottom: 20px;">Aapka Smart Financial Dashboard 📊</h1>
            
            <div style="margin-bottom: 20px;">
                <label style="font-weight: bold; font-size: 18px; margin-right: 10px;">Mahina Select Karein: </label>
                <select id="monthFilter" onchange="updateDashboard()" style="padding: 10px 15px; font-size: 16px; border-radius: 8px; border: 2px solid #3182ce; cursor: pointer;">
                    {options_html}
                </select>
            </div>

            <div style="background: linear-gradient(135deg, #3182ce, #2b6cb0); color: white; padding: 25px 50px; border-radius: 15px; box-shadow: 0 10px 20px rgba(49, 130, 206, 0.3); display: inline-block; margin-bottom: 30px; min-width: 250px;">
                <h2 style="margin: 0; font-size: 18px; font-weight: normal; opacity: 0.9;">Kul Kharcha (Total Spend)</h2>
                <h1 id="grandTotalText" style="margin: 5px 0 0 0; font-size: 48px;">₹{dashboard_data['All']['total']}</h1>
            </div>
            
            <div style="display: flex; justify-content: center; align-items: stretch; gap: 30px; flex-wrap: wrap;">
                
                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 100%; max-width: 830px; margin-bottom: 20px;">
                    <h3 style="color: #2d3748; margin-bottom: 20px;">Kharcha Detail Table</h3>
                    <div id="tableContainer">
                        {dashboard_data['All']['table']}
                    </div>
                </div>
                
                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 400px;">
                    <h3 style="color: #2d3748; margin-bottom: 20px;">Doughnut Chart</h3>
                    <canvas id="myDoughnutChart"></canvas>
                </div>

                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 400px;">
                    <h3 style="color: #2d3748; margin-bottom: 20px;">Bar Chart</h3>
                    <canvas id="myBarChart"></canvas>
                </div>
            </div>
            
            <br><br>
            <a href="/" style="padding: 12px 25px; background-color: #2d3748; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Wapas Jayein</a>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
            // Backend se aane wala data
            const allData = {dashboard_data_json};
            let myDoughnutChart, myBarChart;
            const colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'];

            // Jab page load ho tab chart banayein
            window.onload = function() {{
                const initialData = allData['All'];
                
                // Doughnut Chart Setup
                const ctxD = document.getElementById('myDoughnutChart').getContext('2d');
                myDoughnutChart = new Chart(ctxD, {{
                    type: 'doughnut',
                    data: {{ labels: initialData.labels, datasets: [{{ data: initialData.values, backgroundColor: colors }}] }},
                    options: {{ responsive: true }}
                }});

                // Bar Chart Setup
                const ctxB = document.getElementById('myBarChart').getContext('2d');
                myBarChart = new Chart(ctxB, {{
                    type: 'bar',
                    data: {{ labels: initialData.labels, datasets: [{{ label: 'Kharcha (₹)', data: initialData.values, backgroundColor: colors }}] }},
                    options: {{ responsive: true, scales: {{ y: {{ beginAtZero: true }} }} }}
                }});
            }};

            // Jab user naya mahina select kare tab kya hoga (The Magic Function)
            function updateDashboard() {{
                const selectedMonth = document.getElementById('monthFilter').value;
                const data = allData[selectedMonth];

                // 1. Total Update
                document.getElementById('grandTotalText').innerText = "₹" + data.total;
                
                // 2. Table Update
                document.getElementById('tableContainer').innerHTML = data.table;

                // 3. Charts Update
                myDoughnutChart.data.labels = data.labels;
                myDoughnutChart.data.datasets[0].data = data.values;
                myDoughnutChart.update();

                myBarChart.data.labels = data.labels;
                myBarChart.data.datasets[0].data = data.values;
                myBarChart.update();
            }}
        </script>
        """
    else:
        return "Koi file upload nahi hui."

if __name__ == '__main__':
    app.run(debug=True)