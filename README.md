# Data Science Projects

I'm a second-year data science student in Mumbai, India. This repo collects my projects, each in its own folder with its own README, code and results.

## Projects

| Project | What it answers | Tools |
|---|---|---|
| [Retail churn analysis](retail-churn/) | Which customers are churning, and which lapsed customers are worth winning back? Uses 1.07M retail transactions. | PostgreSQL, Python (pandas, SQLAlchemy, matplotlib), Tableau Public |
| [Credit card default prediction](credit-default/) | Which credit card clients are likely to miss next month's payment, and where should a lender set the risk cutoff? Uses 30,000 clients. | PostgreSQL, Python (pandas, SQLAlchemy, scikit-learn, matplotlib) |
| Project 3 | Coming soon | |
| Project 4 | Coming soon | |
| Project 5 | Coming soon | |

## Highlights

- **Retail churn analysis:** 5,878 customers analysed after cleaning 24.5% of raw rows. Champions are 23.9% of customers but 68.7% of revenue, and 596 lapsed high-value customers are the best win-back target. [Live Tableau dashboard](https://public.tableau.com/app/profile/mayank.saini2678/viz/Retailchurndashboard/Retailchurndashboard).
- **Credit card default prediction:** 22.1% of 30,000 clients defaulted. Gradient boosting reached 0.782 ROC-AUC against 0.744 for logistic regression. At a 0.25 cutoff it catches 59.9% of defaulters with 49.9% precision, and the number of late months, built in SQL, was the second most important feature.

## Contact

GitHub: [dev-mayank-saini](https://github.com/dev-mayank-saini)
