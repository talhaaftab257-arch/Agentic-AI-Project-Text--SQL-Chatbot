SCHEMA_SQL = """
-- Drop tables if they exist
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS marketing_spend;
DROP TABLE IF EXISTS lead_interactions;
DROP TABLE IF EXISTS appointments;
DROP TABLE IF EXISTS leads;
DROP TABLE IF EXISTS campaigns;
DROP TABLE IF EXISTS sales_agents;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- Core Reference Data
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    sku TEXT UNIQUE NOT NULL,
    price REAL NOT NULL,
    category TEXT
);

CREATE TABLE sales_agents (
    agent_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    region TEXT,
    email TEXT UNIQUE NOT NULL
);

-- Marketing & Acquisition Layer
CREATE TABLE campaigns (
    campaign_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_name TEXT NOT NULL,
    channel TEXT NOT NULL, -- e.g., 'Google Ads', 'Facebook Ads', 'Email'
    status TEXT DEFAULT 'active',
    budget REAL,
    start_date DATE,
    end_date DATE
);

CREATE TABLE leads (
    lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    campaign_id INTEGER,
    source TEXT NOT NULL, -- e.g., 'organic', 'paid_search', 'referral'
    status TEXT DEFAULT 'new', -- e.g., 'new', 'contacted', 'qualified', 'lost', 'won'
    score INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(campaign_id) REFERENCES campaigns(campaign_id)
);

CREATE TABLE lead_interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER,
    interaction_type TEXT NOT NULL, -- e.g., 'page_view', 'email_open', 'form_submit'
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
);

-- Sales Pipeline Layer
CREATE TABLE appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER,
    agent_id INTEGER,
    scheduled_time TIMESTAMP NOT NULL,
    status TEXT DEFAULT 'scheduled', -- e.g., 'scheduled', 'completed', 'no-show', 'cancelled'
    outcome TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(lead_id) REFERENCES leads(lead_id),
    FOREIGN KEY(agent_id) REFERENCES sales_agents(agent_id)
);

-- Finance & Revenue Layer
CREATE TABLE invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'unpaid', -- e.g., 'unpaid', 'paid', 'void'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER,
    amount REAL NOT NULL,
    payment_method TEXT, -- e.g., 'credit_card', 'paypal', 'bank_transfer'
    paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(invoice_id) REFERENCES invoices(invoice_id)
);

CREATE TABLE marketing_spend (
    spend_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id INTEGER,
    date DATE NOT NULL,
    amount_spent REAL NOT NULL,
    impressions INTEGER,
    clicks INTEGER,
    FOREIGN KEY(campaign_id) REFERENCES campaigns(campaign_id)
);
"""
