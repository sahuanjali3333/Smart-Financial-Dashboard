from flask import Flask, render_template, request
import pandas as pd
import json

app = Flask(__name__)

def category_batao(text):
    text = str(text).lower()
    
    categories = {
        'Food & Dining': ['zomato', 'swiggy', 'dairy', 'restaurant', 'cafe', 'baker', 'mcdonalds', 'kfc', 'food', 'hotel'],
        'Shopping': ['amazon', 'flipkart', 'myntra', 'ajio', 'reliance', 'mart', 'supermarket', 'store', 'retail'],
        'Transport': ['ola', 'uber', 'rapido', 'petrol', 'fuel', 'hpcl', 'bpcl', 'indian oil', 'irctc', 'ticket', 'metro'],
        'Bills & Subscriptions': ['jio', 'airtel', 'recharge', 'netflix', 'prime', 'electricity', 'water', 'gas', 'broadband', 'emi'],
        'Medical & Health': ['apollo', 'pharmacy', 'hospital', 'clinic', 'medplus', 'medical'],
        'Cash & ATM': ['atm', 'cash', 'withdraw']
    }
    
    for category, keywords in categories.items():
        if any(keyword in text for keyword in keywords):
            return category
            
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
        
        # DATE CLEANING
        df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
        df['Month'] = df['Date'].dt.strftime('%B %Y') 
        
        # --- AI LOGIC START ---
        
        # 1. Smart Insight
        try:
            expense_summary = df.groupby('Category')['Amount'].sum()
            highest_category = expense_summary.idxmax()
            highest_amount = int(expense_summary.max())
            insight_msg = f"💡 AI Insight: You spent the most on '{highest_category}' this month (₹{highest_amount})."
            
            insight_html = f'<div style="background-color: #e6f2ff; color: #004085; padding: 15px; border-radius: 8px; border-left: 5px solid #004085; text-align: left; margin-bottom: 10px;"><strong>{insight_msg}</strong></div>'
        except:
            insight_html = ""

        # 2. Anomaly Detection
        try:
            category_avg = df.groupby('Category')['Amount'].mean()
            def is_anomaly(row):
                cat = row['Category']
                avg = category_avg.get(cat, 0)
                return row['Amount'] > (avg * 2.5) and row['Amount'] > 500
            
            anomalies = df[df.apply(is_anomaly, axis=1)]
            if not anomalies.empty:
                alert_msg = f"⚠️ AI ALERT: System detected {len(anomalies)} unusual/high-value transactions! Please review."
                alert_html = f'<div style="background-color: #ffcccc; color: #cc0000; padding: 15px; border-radius: 8px; margin-bottom: 10px; border-left: 5px solid #cc0000; text-align: left;"><strong>{alert_msg}</strong></div>'
            else:
                alert_html = ""
        except:
            alert_html = ""

        # 3. Subscription Trap & EMI Detector
        try:
            subs_df = df[df['Category'] == 'Bills & Subscriptions']
            if not subs_df.empty:
                subs_total = int(subs_df['Amount'].sum())
                yearly_proj = subs_total * 12
                trap_msg = f" AI Subscription Trap: You spent ₹{subs_total} on Subscriptions/Bills. That's approx ₹{yearly_proj} yearly! Cancel unused ones to save money."
                trap_html = f'<div style="background-color: #fff3cd; color: #856404; padding: 15px; border-radius: 8px; margin-bottom: 10px; border-left: 5px solid #856404; text-align: left;"><strong>{trap_msg}</strong></div>'
            else:
                trap_html = ""
        except:
            trap_html = ""
            
        # --- AI LOGIC END ---

        def process_month_data(temp_df):
            total = int(temp_df['Amount'].sum())
            summary = temp_df.groupby('Category')['Amount'].sum().reset_index()
            result_table = summary.to_html(index=False, border=1)
            pretty_table = result_table.replace('<table border="1" class="dataframe">', '<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 16px;">').replace('<th>', '<th style="background-color: #3182ce; color: white; padding: 12px;">').replace('<td>', '<td style="padding: 12px; border-bottom: 1px solid #e2e8f0;">')

            chart_data = temp_df.groupby('Category')['Amount'].sum()
            labels = list(chart_data.index)
            values = [int(x) for x in chart_data.values]
            
            return {'total': total, 'table': pretty_table, 'labels': labels, 'values': values}

        # DATA PROCESSING
        dashboard_data = {}
        dashboard_data['All'] = process_month_data(df) 
        
        months_list = df['Month'].dropna().unique()
        for m in months_list:
            dashboard_data[m] = process_month_data(df[df['Month'] == m]) 
            
        dashboard_data_json = json.dumps(dashboard_data)

        options_html = '<option value="All">📊 All Data (All Months)</option>'
        for m in months_list:
            options_html += f'<option value="{m}">📅 {m}</option>'

        # Final HTML Code
        return f"""
        <div style="font-family: Arial, sans-serif; text-align: center; background-color: #f4f7f6; padding: 40px; min-height: 100vh; position: relative;">
            
            <div style="position: absolute; top: 20px; right: 30px;">
                <select id="dashLang" onchange="changeDashLang()" style="padding: 5px 10px; border-radius: 5px; cursor: pointer;">
                    <option value="en">🌐 English</option>
                    <option value="hi">🌐 हिंदी</option>
                </select>
            </div>

            <h1 id="dashTitle" style="color: #1a365d; margin-bottom: 20px;">Smart Financial Dashboard 📊</h1>
            
            <div style="margin-bottom: 20px;">
                <label id="lblMonth" style="font-weight: bold; font-size: 18px; margin-right: 10px;">Select Month: </label>
                <select id="monthFilter" onchange="updateDashboard()" style="padding: 10px 15px; font-size: 16px; border-radius: 8px; border: 2px solid #3182ce; cursor: pointer;">
                    {options_html}
                </select>
            </div>

            <div style="max-width: 830px; margin: 0 auto 20px auto;">
                {alert_html}
                {insight_html}
                {trap_html}
            </div>

            <div style="background: linear-gradient(135deg, #3182ce, #2b6cb0); color: white; padding: 25px 50px; border-radius: 15px; box-shadow: 0 10px 20px rgba(49, 130, 206, 0.3); display: inline-block; margin-bottom: 30px; min-width: 250px;">
                <h2 id="lblTotal" style="margin: 0; font-size: 18px; font-weight: normal; opacity: 0.9;">Total Spend</h2>
                <h1 id="grandTotalText" style="margin: 5px 0 0 0; font-size: 48px;">₹{dashboard_data['All']['total']}</h1>
            </div>
            
            <div style="display: flex; justify-content: center; align-items: stretch; gap: 30px; flex-wrap: wrap;">
                
                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 100%; max-width: 830px; margin-bottom: 20px;">
                    <h3 id="lblTable" style="color: #2d3748; margin-bottom: 20px;">Expense Detail Table</h3>
                    
                    <input type="text" id="searchInput" onkeyup="searchTable()" placeholder=" Search Category..." style="width: 100%; padding: 10px; margin-bottom: 15px; border-radius: 5px; border: 1px solid #ccc; font-size: 16px; box-sizing: border-box;">

                    <div id="tableContainer">
                        {dashboard_data['All']['table']}
                    </div>
                </div>
                
                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 400px;">
                    <h3 style="color: #2d3748; margin-bottom: 20px;">Category Distribution</h3>
                    <canvas id="myDoughnutChart"></canvas>
                </div>

                <div style="background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 400px;">
                    <h3 style="color: #2d3748; margin-bottom: 20px;">Expense Bar Chart</h3>
                    <canvas id="myBarChart"></canvas>
                </div>
            </div>
            
            <br><br>
            <a href="/" id="btnBack" style="padding: 12px 25px; background-color: #2d3748; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Go Back</a>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
            // Translation Dictionary for Dashboard
            const dashTrans = {{
                en: {{
                    dashTitle: "Smart Financial Dashboard 📊",
                    lblMonth: "Select Month: ",
                    lblTotal: "Total Spend",
                    lblTable: "Expense Detail Table",
                    btnBack: "Go Back",
                    searchPlace: " Search Category..."
                }},
                hi: {{
                    dashTitle: "स्मार्ट फाइनेंशियल डैशबोर्ड 📊",
                    lblMonth: "महीना चुनें: ",
                    lblTotal: "कुल खर्चा (Total Spend)",
                    lblTable: "खर्चा डिटेल टेबल",
                    btnBack: "वापस जाएं",
                    searchPlace: " कैटेगरी सर्च करें..."
                }}
            }};

            function changeDashLang() {{
                let lang = document.getElementById("dashLang").value;
                document.getElementById("dashTitle").innerText = dashTrans[lang].dashTitle;
                document.getElementById("lblMonth").innerText = dashTrans[lang].lblMonth;
                document.getElementById("lblTotal").innerText = dashTrans[lang].lblTotal;
                document.getElementById("lblTable").innerText = dashTrans[lang].lblTable;
                document.getElementById("btnBack").innerText = dashTrans[lang].btnBack;
                document.getElementById("searchInput").placeholder = dashTrans[lang].searchPlace;
            }}

            const allData = {dashboard_data_json};
            let myDoughnutChart, myBarChart;
            const colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40', '#8A2BE2', '#00FA9A'];

            window.onload = function() {{
                const initialData = allData['All'];
                
                const ctxD = document.getElementById('myDoughnutChart').getContext('2d');
                myDoughnutChart = new Chart(ctxD, {{
                    type: 'doughnut',
                    data: {{ labels: initialData.labels, datasets: [{{ data: initialData.values, backgroundColor: colors }}] }},
                    options: {{ responsive: true }}
                }});

                const ctxB = document.getElementById('myBarChart').getContext('2d');
                myBarChart = new Chart(ctxB, {{
                    type: 'bar',
                    data: {{ labels: initialData.labels, datasets: [{{ label: 'Expense (₹)', data: initialData.values, backgroundColor: colors }}] }},
                    options: {{ responsive: true, scales: {{ y: {{ beginAtZero: true }} }} }}
                }});
            }};

            function updateDashboard() {{
                const selectedMonth = document.getElementById('monthFilter').value;
                const data = allData[selectedMonth];

                document.getElementById('grandTotalText').innerText = "₹" + data.total;
                document.getElementById('tableContainer').innerHTML = data.table;

                myDoughnutChart.data.labels = data.labels;
                myDoughnutChart.data.datasets[0].data = data.values;
                myDoughnutChart.update();

                myBarChart.data.labels = data.labels;
                myBarChart.data.datasets[0].data = data.values;
                myBarChart.update();
            }}

            function searchTable() {{
                let input = document.getElementById("searchInput").value.toUpperCase();
                let tableContainer = document.getElementById("tableContainer");
                let table = tableContainer.getElementsByTagName("table")[0];
                if (!table) return;
                
                let rows = table.getElementsByTagName("tr");
                for (let i = 1; i < rows.length; i++) {{
                    let rowText = rows[i].innerText;
                    if (rowText.toUpperCase().indexOf(input) > -1) {{
                        rows[i].style.display = "";
                    }} else {{
                        rows[i].style.display = "none";
                    }}
                }}
            }}
        </script>
        """
    else:
        return "No file uploaded."

if __name__ == '__main__':
    app.run(debug=True)