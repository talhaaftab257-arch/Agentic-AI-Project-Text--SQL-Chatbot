import datetime
import random
from database.db_manager import init_db, get_connection
from database.schema import SCHEMA_SQL

def seed_database():
    print("Initializing Database with Schema...")
    init_db(SCHEMA_SQL)
    
    conn = get_connection()
    cursor = conn.cursor()

    # Seed Customers
    first_names = ["John", "Jane", "Alice", "Bob", "Charlie", "David", "Emma", "Fiona", "George", "Hannah"]
    last_names = ["Smith", "Doe", "Johnson", "Brown", "Miller", "Davis", "Garcia", "Rodriguez", "Wilson", "Thomas"]
    customers = []
    
    # Generate 100 customers
    start_date = datetime.datetime(2026, 1, 1)
    for i in range(100):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"
        created_at = start_date + datetime.timedelta(days=random.randint(0, 180))
        cursor.execute(
            "INSERT INTO customers (first_name, last_name, email, created_at) VALUES (?, ?, ?, ?)",
            (fn, ln, email, created_at.strftime("%Y-%m-%d %H:%M:%S"))
        )
        customers.append((cursor.lastrowid, created_at))

    # Seed Products
    products = [
        ("Starter Plan", "START-01", 49.00, "SaaS"),
        ("Growth Plan", "GROW-02", 99.00, "SaaS"),
        ("Enterprise Plan", "ENT-03", 299.00, "SaaS"),
        ("Consulting Hour", "CONS-04", 150.00, "Service")
    ]
    for p in products:
        cursor.execute(
            "INSERT INTO products (product_name, sku, price, category) VALUES (?, ?, ?, ?)",
            p
        )

    # Seed Sales Agents
    agents = [
        ("Sarah", "Connor", "North", "sarah.c@company.com"),
        ("Michael", "Scott", "East", "michael.s@company.com"),
        ("Dwight", "Schrute", "East", "dwight.s@company.com"),
        ("Jim", "Halpert", "West", "jim.h@company.com")
    ]
    agent_ids = []
    for a in agents:
        cursor.execute(
            "INSERT INTO sales_agents (first_name, last_name, region, email) VALUES (?, ?, ?, ?)",
            a
        )
        agent_ids.append(cursor.lastrowid)

    # Seed Campaigns
    campaigns = [
        ("Q1 Google Ads", "Google Ads", "active", 5000.0, "2026-01-01", "2026-03-31"),
        ("Q2 Google Ads", "Google Ads", "active", 6000.0, "2026-04-01", "2026-06-30"),
        ("Facebook Retargeting", "Facebook Ads", "active", 3000.0, "2026-01-15", "2026-06-30"),
        ("Newsletter Promo", "Email", "active", 500.0, "2026-02-01", "2026-06-30")
    ]
    campaign_ids = []
    for c in campaigns:
        cursor.execute(
            "INSERT INTO campaigns (campaign_name, channel, status, budget, start_date, end_date) VALUES (?, ?, ?, ?, ?, ?)",
            c
        )
        campaign_ids.append(cursor.lastrowid)

    # Seed Leads
    sources = ["organic", "paid_search", "referral", "social", "email"]
    statuses = ["new", "contacted", "qualified", "lost", "won"]
    leads = []
    
    for cust_id, cust_date in customers:
        # Create 1-2 leads per customer
        for _ in range(random.randint(1, 2)):
            campaign_id = random.choice(campaign_ids)
            source = "paid_search" if campaign_id in [1, 2, 3] else random.choice(sources)
            status = random.choice(statuses)
            score = random.randint(10, 100)
            lead_date = cust_date + datetime.timedelta(hours=random.randint(1, 24))
            cursor.execute(
                "INSERT INTO leads (customer_id, campaign_id, source, status, score, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (cust_id, campaign_id, source, status, score, lead_date.strftime("%Y-%m-%d %H:%M:%S"))
            )
            leads.append((cursor.lastrowid, status, lead_date, cust_id))

    # Seed Lead Interactions & Funnel Progression
    interaction_types = ["page_view", "email_open", "form_submit"]
    for lead_id, status, lead_date, _ in leads:
        # Generate 1-5 interactions
        curr_date = lead_date
        for _ in range(random.randint(1, 5)):
            curr_date += datetime.timedelta(days=random.randint(0, 3))
            itype = random.choice(interaction_types)
            cursor.execute(
                "INSERT INTO lead_interactions (lead_id, interaction_type, details, created_at) VALUES (?, ?, ?, ?)",
                (lead_id, itype, f"User triggered {itype}", curr_date.strftime("%Y-%m-%d %H:%M:%S"))
            )

    # Seed Appointments
    appointment_statuses = ["scheduled", "completed", "no-show", "cancelled"]
    outcomes = ["Demo presented", "No interest", "Follow-up scheduled", "Negotiating contract"]
    
    for lead_id, status, lead_date, _ in leads:
        if status in ["qualified", "won", "lost"] and random.random() > 0.3:
            agent_id = random.choice(agent_ids)
            appt_date = lead_date + datetime.timedelta(days=random.randint(2, 10))
            appt_status = "completed" if status in ["won", "lost"] else random.choice(appointment_statuses)
            outcome = random.choice(outcomes) if appt_status == "completed" else None
            cursor.execute(
                "INSERT INTO appointments (lead_id, agent_id, scheduled_time, status, outcome, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (lead_id, agent_id, appt_date.strftime("%Y-%m-%d %H:%M:%S"), appt_status, outcome, lead_date.strftime("%Y-%m-%d %H:%M:%S"))
            )

    # Seed Invoices and Payments
    for cust_id, cust_date in customers:
        if random.random() > 0.4:
            # Generate invoice
            amount = random.choice([49.00, 99.00, 299.00, 150.00, 450.00])
            inv_status = "paid" if random.random() > 0.2 else "unpaid"
            inv_date = cust_date + datetime.timedelta(days=random.randint(5, 20))
            cursor.execute(
                "INSERT INTO invoices (customer_id, amount, status, created_at) VALUES (?, ?, ?, ?)",
                (cust_id, amount, inv_status, inv_date.strftime("%Y-%m-%d %H:%M:%S"))
            )
            invoice_id = cursor.lastrowid

            if inv_status == "paid":
                pay_date = inv_date + datetime.timedelta(hours=random.randint(1, 48))
                pay_method = random.choice(["credit_card", "paypal", "bank_transfer"])
                cursor.execute(
                    "INSERT INTO payments (invoice_id, amount, payment_method, paid_at) VALUES (?, ?, ?, ?)",
                    (invoice_id, amount, pay_method, pay_date.strftime("%Y-%m-%d %H:%M:%S"))
                )

    # Seed Marketing Spend
    for c_id in campaign_ids:
        # Seed daily spend for 6 months (180 days)
        campaign_start = datetime.date(2026, 1, 1)
        for d in range(180):
            day = campaign_start + datetime.timedelta(days=d)
            amount_spent = round(random.uniform(20.0, 150.0), 2)
            impressions = random.randint(1000, 10000)
            clicks = int(impressions * random.uniform(0.01, 0.05))
            cursor.execute(
                "INSERT INTO marketing_spend (campaign_id, date, amount_spent, impressions, clicks) VALUES (?, ?, ?, ?, ?)",
                (c_id, day.strftime("%Y-%m-%d"), amount_spent, impressions, clicks)
            )

    conn.commit()
    conn.close()
    print("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_database()
