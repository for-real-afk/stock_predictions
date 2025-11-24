from flask import Flask, render_template_string, request
import random

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Price Forecaster</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 min-h-screen">
    <div class="container mx-auto px-4 py-12">
        <div class="max-w-2xl mx-auto">
            <!-- Header -->
            <div class="text-center mb-12">
                <h1 class="text-5xl font-bold text-white mb-4">
                    📈 Stock Price Forecaster
                </h1>
                <p class="text-purple-200 text-lg">
                    7-Day Simple Moving Average Prediction
                </p>
            </div>

            <!-- Input Form -->
            <div class="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-8 mb-8 border border-white/20">
                <form method="POST" class="space-y-6">
                    <div>
                        <label for="price" class="block text-white font-semibold mb-2 text-lg">
                            Starting Stock Price ($)
                        </label>
                        <input 
                            type="number" 
                            id="price" 
                            name="price" 
                            step="0.01" 
                            min="0.01"
                            value="{{ starting_price if starting_price else '150.00' }}"
                            required
                            class="w-full px-6 py-4 rounded-xl bg-white/20 border-2 border-purple-300/50 text-white placeholder-purple-200 text-xl font-semibold focus:outline-none focus:ring-4 focus:ring-purple-500/50 focus:border-purple-400 transition-all"
                            placeholder="150.00"
                        >
                    </div>
                    <button 
                        type="submit"
                        class="w-full bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white font-bold py-4 px-6 rounded-xl text-lg shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200"
                    >
                        Generate Forecast
                    </button>
                </form>
            </div>

            <!-- Forecast Results -->
            {% if forecast %}
            <div class="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-8 border border-white/20">
                <h2 class="text-2xl font-bold text-white mb-6 flex items-center">
                    <span class="mr-3">📊</span>
                    7-Day Price Forecast
                </h2>
                
                <div class="overflow-hidden rounded-xl border border-white/20">
                    <table class="w-full">
                        <thead>
                            <tr class="bg-purple-600/50">
                                <th class="px-6 py-4 text-left text-white font-bold text-lg">Day</th>
                                <th class="px-6 py-4 text-right text-white font-bold text-lg">Predicted Price</th>
                                <th class="px-6 py-4 text-right text-white font-bold text-lg">Change</th>
                            </tr>
                        </thead>
                        <tbody class="bg-white/5">
                            {% for day in forecast %}
                            <tr class="border-t border-white/10 hover:bg-white/10 transition-colors">
                                <td class="px-6 py-4 text-white font-semibold text-lg">
                                    {% if day.day == 0 %}
                                        Starting
                                    {% else %}
                                        Day {{ day.day }}
                                    {% endif %}
                                </td>
                                <td class="px-6 py-4 text-right text-white font-bold text-xl">
                                    ${{ "%.2f"|format(day.price) }}
                                </td>
                                <td class="px-6 py-4 text-right font-bold text-lg">
                                    {% if day.change is not none %}
                                        {% if day.change > 0 %}
                                            <span class="text-green-400">
                                                ▲ ${{ "%.2f"|format(day.change) }} (+{{ "%.2f"|format(day.change_pct) }}%)
                                            </span>
                                        {% elif day.change < 0 %}
                                            <span class="text-red-400">
                                                ▼ ${{ "%.2f"|format(day.change|abs) }} ({{ "%.2f"|format(day.change_pct) }}%)
                                            </span>
                                        {% else %}
                                            <span class="text-gray-400">
                                                — $0.00 (0.00%)
                                            </span>
                                        {% endif %}
                                    {% else %}
                                        <span class="text-gray-400">—</span>
                                    {% endif %}
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>

                <!-- Summary Stats -->
                <div class="mt-6 grid grid-cols-2 gap-4">
                    <div class="bg-white/5 rounded-xl p-4 border border-white/10">
                        <p class="text-purple-200 text-sm mb-1">Starting Price</p>
                        <p class="text-white font-bold text-xl">${{ "%.2f"|format(starting_price) }}</p>
                    </div>
                    <div class="bg-white/5 rounded-xl p-4 border border-white/10">
                        <p class="text-purple-200 text-sm mb-1">Final Price (Day 7)</p>
                        <p class="text-white font-bold text-xl">${{ "%.2f"|format(forecast[-1].price) }}</p>
                    </div>
                </div>

                <div class="mt-4 bg-purple-500/20 rounded-xl p-4 border border-purple-400/30">
                    <p class="text-purple-100 text-sm">
                        <strong>Note:</strong> This forecast uses a simple 3-day moving average with ±2% random variance. 
                        This is a simulation for educational purposes only and should not be used for actual trading decisions.
                    </p>
                </div>
            </div>
            {% endif %}
        </div>
    </div>
</body>
</html>
'''

def generate_forecast(starting_price, days=7):
    """
    Generate a 7-day stock price forecast using a simple moving average.
    Each day's price is the average of the previous three days plus a random variance of ±2%.
    """
    forecast = []
    prices = [starting_price, starting_price, starting_price]  # Initialize with starting price
    
    # Day 0 (starting point)
    forecast.append({
        'day': 0,
        'price': starting_price,
        'change': None,
        'change_pct': None
    })
    
    # Generate forecast for days 1-7
    for day in range(1, days + 1):
        # Calculate 3-day moving average
        moving_avg = sum(prices[-3:]) / 3
        
        # Add random variance (±2%)
        variance = random.uniform(-0.02, 0.02)
        new_price = moving_avg * (1 + variance)
        
        # Calculate change from previous day
        previous_price = prices[-1]
        change = new_price - previous_price
        change_pct = (change / previous_price) * 100
        
        forecast.append({
            'day': day,
            'price': new_price,
            'change': change,
            'change_pct': change_pct
        })
        
        prices.append(new_price)
    
    return forecast

@app.route('/', methods=['GET', 'POST'])
def index():
    forecast = None
    starting_price = None
    
    if request.method == 'POST':
        try:
            starting_price = float(request.form['price'])
            if starting_price <= 0:
                starting_price = 150.00
            
            # Set seed for reproducibility within the same request
            random.seed()
            forecast = generate_forecast(starting_price)
        except (ValueError, KeyError):
            starting_price = 150.00
    
    return render_template_string(HTML_TEMPLATE, forecast=forecast, starting_price=starting_price)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)