"""
Generates a SaaS subscription inventory for a fictional 45-person company
(Meridian Digital), deliberately built with the real, common sprawl
patterns: tools nobody's logged into in months, duplicate tools covering
the same job, and licensed seats nobody's actually using.
"""
import numpy as np
import pandas as pd

np.random.seed(23)

TOOLS = [
    # (name, category, monthly_cost_zar, licensed_seats, typical_active_pct, department)
    ("Slack", "Communication", 3200, 45, 0.95, "Company-wide"),
    ("Microsoft Teams", "Communication", 2100, 45, 0.15, "Company-wide"),   # duplicate of Slack, barely used
    ("Asana", "Project Management", 2800, 30, 0.80, "Operations"),
    ("Monday.com", "Project Management", 3400, 25, 0.10, "Marketing"),      # duplicate, mostly abandoned
    ("Trello", "Project Management", 850, 15, 0.05, "Design"),               # duplicate, nearly unused
    ("Figma", "Design", 4200, 12, 0.90, "Design"),
    ("Adobe Creative Cloud", "Design", 6800, 10, 0.40, "Design"),
    ("Salesforce", "CRM", 8900, 18, 0.85, "Sales"),
    ("HubSpot", "CRM", 5200, 12, 0.08, "Marketing"),                          # duplicate CRM, abandoned
    ("Zoom", "Communication", 1800, 45, 0.70, "Company-wide"),
    ("Google Workspace", "Productivity", 4500, 45, 0.98, "Company-wide"),
    ("Notion", "Productivity", 1600, 40, 0.55, "Company-wide"),
    ("Confluence", "Productivity", 2200, 20, 0.03, "Engineering"),            # near-zero usage
    ("Jira", "Dev Tools", 3100, 15, 0.88, "Engineering"),
    ("GitHub", "Dev Tools", 2400, 15, 0.92, "Engineering"),
    ("GitLab", "Dev Tools", 1900, 8, 0.02, "Engineering"),                    # duplicate of GitHub, abandoned
    ("Datadog", "Analytics", 5600, 8, 0.75, "Engineering"),
    ("Google Analytics 360", "Analytics", 3800, 6, 0.20, "Marketing"),
    ("Mixpanel", "Analytics", 2900, 6, 0.05, "Marketing"),                    # duplicate analytics, abandoned
    ("BambooHR", "HR", 2600, 45, 0.60, "HR"),
    ("Greenhouse", "HR", 3200, 5, 0.15, "HR"),
    ("Canva Pro", "Design", 950, 20, 0.65, "Marketing"),
    ("Mailchimp", "Marketing", 1400, 8, 0.45, "Marketing"),
    ("ActiveCampaign", "Marketing", 2100, 6, 0.03, "Marketing"),              # duplicate, abandoned
    ("Zendesk", "Support", 4100, 10, 0.80, "Support"),
    ("Intercom", "Support", 3600, 8, 0.10, "Support"),                       # duplicate support tool
    ("1Password", "Security", 1200, 45, 0.90, "Company-wide"),
    ("LastPass", "Security", 900, 15, 0.02, "Operations"),                   # duplicate, abandoned
    ("Loom", "Communication", 750, 25, 0.35, "Company-wide"),
    ("Calendly", "Productivity", 600, 20, 0.72, "Sales"),
]


def generate_subscriptions():
    rows = []
    for name, category, cost, seats, active_pct, dept in TOOLS:
        active_users = max(0, int(seats * active_pct + np.random.normal(0, seats * 0.05)))
        active_users = min(active_users, seats)

        if active_pct < 0.15:
            last_login_days_ago = int(np.random.uniform(75, 210))
        elif active_pct < 0.5:
            last_login_days_ago = int(np.random.uniform(20, 70))
        else:
            last_login_days_ago = int(np.random.uniform(0, 10))

        auto_renew = bool(np.random.random() < 0.75)

        rows.append({
            "tool_name": name,
            "category": category,
            "department": dept,
            "monthly_cost_zar": cost,
            "licensed_seats": seats,
            "active_users_30d": active_users,
            "last_login_days_ago": last_login_days_ago,
            "auto_renew": auto_renew,
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate_subscriptions()
    df.to_csv("data/meridian_saas_subscriptions.csv", index=False)
    print(f"Generated {len(df)} subscriptions, total monthly spend: R{df['monthly_cost_zar'].sum():,.0f}")
