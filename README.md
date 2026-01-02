# Zomato Delivery Operations Analytics

Comparative analytics of **delivery time** and **service quality** across different operational conditions in Zomato’s delivery operations.

---

## 1. Project Overview

Food delivery platforms compete on **speed, reliability, and service quality**. This project analyzes how Zomato’s delivery performance changes under different **cities, traffic levels, weather, vehicle conditions, time of day, and festival days**.

The analysis combines:

- Exploratory data analysis (EDA)
- Statistical tests (Kruskal–Wallis and independent t-test)
- Interactive dashboards built with **Streamlit**

Goal: provide **actionable, measurable recommendations** to improve delivery time and rider service quality.

---

## 2. Problem Statement

> **How does delivery performance and service quality differ across different operational conditions in Zomato’s delivery operations?**

---

## 3. Objective

> **To analyze and compare delivery time and service quality across different operational conditions in Zomato delivery operations.**

---

## 4. Dataset

- **Source**: Public Zomato delivery dataset from Kaggle  
- **Size**: 45,584 rows, 20 columns  
- **Key fields**:
  - `Delivery_person_Age`, `Delivery_person_Ratings`
  - Restaurant and delivery location latitude / longitude
  - `Order_Date`, `Time_Ordered`, `Time_Order_picked`
  - `Weather_conditions`, `Road_traffic_density`, `Vehicle_condition`
  - `Type_of_order`, `Type_of_vehicle`, `Multiple_deliveries`, `Festival`, `City`
  - `Time_taken (min)` – target metric for delivery time

---

## 5. Data Preprocessing

Main preprocessing steps:

1. **Type conversion**
   - Convert date and time columns to proper datetime types.

2. **Duplicate handling**
   - No duplicate records found in the raw dataset.

3. **Missing values**
   - Categorical columns: imputed with **mode**.
   - Numerical columns: imputed with **KNNImputer (k = 5)**.

4. **Outliers**
   - Outliers in key numeric fields handled using **IQR (Interquartile Range)** rules.

---

## 6. Analysis & Methods

### 6.1 Service Quality (Delivery Person Ratings)

- Descriptive statistics and distribution plots by:
  - **City**
  - **Road_traffic_density**
  - **Weather_conditions**
  - **Vehicle_condition**
  - **Type_of_vehicle**
  - **Festival**

- **Kruskal–Wallis tests** to compare ratings across groups for:
  - City
  - Traffic density
  - Weather
  - Vehicle condition
  - Vehicle type

- **Independent t-test** for ratings:
  - `Festival = Yes` vs `Festival = No`

### 6.2 Delivery Time

- Descriptive statistics for `Time_taken (min)` and `Delivery Status` (On Time vs Late).
- Grouped analysis and **Kruskal–Wallis tests** for delivery time by:
  - City
  - Traffic density
  - Weather conditions
  - Vehicle condition
- Time-of-day patterns:
  - Number of orders, number of active riders, and average delivery time by `Time_Ordered`.

---

## 7. Dashboards

The project includes two main Streamlit dashboards:

1. **Service Quality Dashboard**
   - Total delivery persons, total deliveries, average rating, average rider age
   - Deliveries by city, traffic, weather, vehicle type, festival
   - Ratings distributions by key categorical variables

2. **Delivery Time Dashboard**
   - Average delivery time and distance
   - On-time vs late delivery rate
   - Average delivery time by city, traffic, weather, and vehicle condition
   - Time-of-day charts: orders vs delivery time, riders vs delivery time

Deployed app (example):  
`https://zomato-delivery-operations-analytics.streamlit.app/`

---

## 8. Key Findings

### 8.1 Service Quality

- Dataset contains **1,063 delivery persons** handling about **30K orders**.  
- Average delivery person rating is **4.7 / 5**, with an average age of **30 years**.  
- Ratings **differ significantly** (Kruskal–Wallis, *p* < 0.001) across:
  - **City**: Metropolitan, Urban, Semi-Urban
  - **Road_traffic_density**: Low, Medium, High, Jam
  - **Weather_conditions**
  - **Vehicle_condition**
  - **Type_of_vehicle**
- Ratings on **festival days** differ significantly from non-festival days (independent t-test, *p* < 0.001).

### 8.2 Delivery Time

- **Average delivery time**: **26 minutes**  
- **Average distance**: **26.4 km**  
- **On-time rate**: ~**69.8%**, **late deliveries**: ~**30.2%**  
- By **city**:
  - Semi-Urban ≈ **49.7 min**, Metropolitan ≈ **27.2 min**, Urban ≈ **23.0 min** (Kruskal–Wallis *p* < 0.001).
- By **traffic**:
  - Jam ≈ **31.1 min**, High ≈ **27.2 min**, Medium ≈ **26.7 min**, Low ≈ **21.3 min** (Kruskal–Wallis *p* < 0.001).
- By **weather**:
  - Slowest under **Fog / Cloudy** (~29 min), fastest under **Sunny** (~21.9 min), with significant differences across weather types.
- By **vehicle condition**:
  - Poor ≈ **30.2 min** vs Good / Moderate ≈ **24.5 min** (Kruskal–Wallis *p* < 0.001).
- **Time-of-day pattern**:
  - Around **midday**, orders and active riders are still relatively low, yet average delivery time is high, suggesting an **inefficiency window**.
  - From **late afternoon to evening**, both orders and riders increase, while delivery time becomes **more stable and slightly lower**, indicating better capacity–demand balance.

---

## 9. Business Recommendations (with Targets)

1. **Balance capacity by time of day**
   - Adjust shifts and break times so more riders are active before the afternoon peak.
   - **Target**: keep midday average delivery time at or below **26 minutes** (same as daily average).

2. **Focus on high-risk locations**
   - Semi-Urban areas and Jam traffic segments show the longest delivery times.
   - **Target**: reduce Semi-Urban average time to **< 40 minutes** and Jam-traffic average to **< 30 minutes**.

3. **Use segment-based ETA and staffing rules**
   - Define **SLA (Service Level Agreement)** per segment, for example:
     - Metro + Low traffic: **25 min**
     - Semi-Urban + Jam: **35 min**
   - **Target**: deliver at least **80% of orders** in each segment within its SLA, monitored as `% orders meeting SLA`.

4. **Improve vehicle condition**
   - Introduce regular inspections and minimum standards.
   - **Target**: reduce poor-condition vehicles from **~33% to < 15%**, and monitor the drop in delivery time for this group.

5. **Prepare playbooks for bad weather and festivals**
   - Define clear operational plans for foggy/cloudy days and festival periods, including extra riders, stricter batching, and proactive customer updates.
   - **Target**: limit extra delay on these days to **no more than 3–5 minutes** compared with normal days.

6. **Monitor delivery time and late-rate by segment**
   - Track KPIs by **city, traffic, weather, vehicle condition, time of day, and festival status** in a live dashboard.
   - **Target**: reduce overall late-rate from **~30% to < 20%** while maintaining average delivery time at **≤ 26 minutes**.

---

## 10. Tech Stack

- **Language**: Python
- **Libraries**: pandas, numpy, scipy, seaborn, matplotlib / plotly, scikit-learn
- **Dashboard**: Power BI
- **App Framework**: Streamlit  
- **Data Storage**: Local Excel file (`Zomato Dataset Clean.xlsx`)

---

## 11. Project Structure

```text
.
├── zomato.py                     # Main Streamlit app
├── Zomato Dataset Clean.xlsx     # Cleaned dataset
├── Zomato project DA.pdf         # Slide deck / report
├── README.md                     # Project documentation
└── requirements.txt              # Python dependencies (recommended)
