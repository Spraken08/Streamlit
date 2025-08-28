# Northwind Executive Dashboard

A comprehensive Streamlit-based executive dashboard for Northwind Traders, providing real-time business intelligence and analytics across multiple operational areas.

## 📊 Dashboard Overview

This interactive dashboard offers executives and managers a complete view of Northwind's performance with the following key features:

### 🎯 Key Capabilities
- **Real-time KPIs**: Revenue, growth, margins, and customer satisfaction metrics
- **Interactive Filtering**: Date ranges, regions, categories, suppliers, and more
- **Predictive Analytics**: Revenue forecasting and trend analysis
- **Alert System**: Automated notifications for critical business events
- **Multi-dimensional Analysis**: Customer retention, operations, market growth, product performance, and supply chain insights

## 🚀 Features by Tab

### 1. 📊 Executive Overview
- Key Performance Indicators (KPIs)
- Revenue trends and growth analysis
- Customer acquisition metrics
- Real-time alert panel

### 2. 🔄 Customer Retention
- Customer segmentation analysis
- Churn risk assessment
- Loyalty program performance
- High-risk customer identification

### 3. ⚡ Operations
- Order processing time analysis
- On-time delivery rates
- Quality control metrics
- Inventory turnover calculations

### 4. 📈 Market Growth
- Regional revenue performance
- Product category analysis
- New customer acquisition
- High-margin product tracking

### 5. 📦 Product Performance
- Top product revenue analysis
- Return rate monitoring
- Product quality ratings
- Gross margin analysis

### 6. 🚛 Supply Chain
- Supplier performance metrics
- Lead time analysis
- Risk assessment
- Supplier quality ratings

### 7. 🔮 Forecast
- Revenue forecasting (6-month projection)
- Trend analysis using linear regression
- Predictive insights for planning

### 8. 🚨 Alerts
- Real-time critical event notifications
- Delayed order tracking
- Quality failure alerts
- Supplier performance warnings

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or download the project files**

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

4. **Prepare your data**
   - Place your `northwind_bi_flat.csv` file in the project directory
   - Ensure the CSV contains the required columns (see Data Requirements section)

## 📋 Data Requirements

The dashboard expects a CSV file named `northwind_bi_flat.csv` with the following key columns:

### Required Columns
- `OrderID`, `OrderDate`, `ShippedDate`
- `CustomerID`, `CustomerCompany`, `CustomerRegion`
- `ProductID`, `ProductName`, `ProductCategory`
- `SupplierID`, `SupplierCompany`
- `LineTotal`, `OrderQuantity`, `UnitPrice`

### Optional Columns (enhance functionality)
- `ChurnRiskScore`, `CustomerLifetimeValue`, `LoyaltyProgramStatus`
- `CustomerSatisfactionRating`, `ProductQualityRating`, `ProductReturnRate`
- `ProductGrossMarginPercent`, `ProductIsHighMargin`
- `SupplierQualityRating`, `SupplierLeadTimeDays`, `SupplierRiskCategory`
- `OrderProcessingTimeMinutes`, `DeliveryOnTime`, `QualityCheckFlag`
- `DeliveryIncidentFlag`, `AcquisitionChannel`, `IsRepeatPurchase`

## 🚀 Running the Dashboard

1. **Navigate to the project directory**
   ```bash
   cd path/to/your/dashboard/directory
   ```

2. **Run the Streamlit app**
   ```bash
   streamlit run app.py
   ```

3. **Access the dashboard**
   - Open your web browser
   - Navigate to the URL shown in the terminal (typically `http://localhost:8501`)

## 📖 Usage Guide

### Navigation
- Use the sidebar filters to customize your data view
- Click on different tabs to explore various aspects of the business
- All visualizations are interactive - hover for details, zoom, and filter as needed

### Filtering Data
- **Date Range**: Select custom date periods for analysis
- **Multi-select Filters**: Choose specific regions, categories, suppliers, etc.
- **Select All**: Use checkboxes to quickly select/deselect all options

### Exporting Data
- Download buttons are available throughout the dashboard
- Export filtered datasets, high-risk customers, and performance reports

## 🔧 Customization

### Adding New Metrics
1. Add new columns to your CSV data
2. Update the `safe_metric_calculation()` function if needed
3. Add new metric cards in the appropriate tab

### Modifying Visualizations
- Charts use Plotly Express for easy customization
- Update colors, layouts, and chart types in the respective tab sections

### Extending Forecast Models
- Current forecast uses simple linear regression
- Replace with more sophisticated models (ARIMA, Prophet, etc.) in the Forecast tab

## 📊 Business Intelligence Insights

The dashboard supports key business initiatives:

### Customer Retention & Loyalty
- Target high-risk customers for retention campaigns
- Optimize loyalty program effectiveness
- Increase customer lifetime value through personalized offers

### Operational Efficiency
- Monitor and reduce order processing times
- Improve on-time delivery rates
- Enhance quality control processes

### Market Expansion
- Identify high-performing regions for expansion
- Focus on profitable product categories
- Track new customer acquisition trends

### Product Optimization
- Prioritize top-performing products
- Reduce return rates through quality improvements
- Optimize pricing for better margins

### Supply Chain Enhancement
- Monitor supplier performance
- Reduce lead times through partnership optimization
- Diversify supplier base to mitigate risks

## 🐛 Troubleshooting

### Common Issues

**Data File Not Found**
- Ensure `northwind_bi_flat.csv` is in the correct directory
- Check file permissions and path

**Missing Columns**
- The dashboard handles missing columns gracefully
- Some features may be limited if key columns are absent

**Performance Issues**
- Large datasets may cause slow loading
- Consider filtering data or optimizing the CSV file

**Package Installation Errors**
- Ensure you have the correct Python version
- Try updating pip: `pip install --upgrade pip`

## 📝 License

This project is provided as-is for educational and business intelligence purposes.

## 👨‍💻 Author

Prepared by: **Jemmar Padernal**

## 📞 Support

For questions or issues with the dashboard:
1. Check the troubleshooting section above
2. Verify your data format matches the requirements
3. Ensure all required packages are installed correctly

---

**Last Updated:** August 28, 2025
