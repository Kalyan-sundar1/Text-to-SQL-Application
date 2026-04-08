import os
import re
from openai import OpenAI
from dotenv import load_dotenv

os.environ.pop("SSL_CERT_FILE", None)

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
MODEL = os.getenv("MODEL_NAME")

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

def validate_sql(sql):
    if "sqlite_sequence" in sql.lower():
        return "SELECT 1"
    return sql

def remove_comments(sql):
    # remove lines starting with —
    sql = re.sub(r"—.*", "", sql)
    sql = re.sub(r"--.*", "", sql)
    return sql.strip()

def clean_sql(response):
    sql = extract_single_sql(response)
    sql = remove_comments(sql)
    return sql

def extract_single_sql(text):
    # Remove code blocks
    text = text.replace("```sql", "").replace("```", "")

    # Extract first SELECT ... ;
    matches = re.findall(r"(SELECT .*?;)", text, re.IGNORECASE | re.DOTALL)

    if matches:
        return matches[0].strip()

    # fallback if no semicolon
    matches = re.findall(r"(SELECT .*?$)", text, re.IGNORECASE | re.DOTALL)
    if matches:
        return matches[0].strip() + ";"

    return "SELECT 1;"


def generate_sql(user_query, schema):
    prompt = f"""
You are an expert SQLite SQL generator.

Database Schema:
{schema}

STRICT RULES:
- Use ONLY columns that exist in the given schema
- Do NOT mix columns between tables
- Use EXACT table names from schema (e.g., mediatypes, genres)
- employees table does NOT have SupportRepId
- customers table has SupportRepId
- Table names are case-sensitive
- Use EXACT table names from schema (e.g., mediatypes, genres)
- Do NOT change casing
- Do NOT invent tables
- Return ONLY ONE SQL query
- DO NOT return multiple queries
- DO NOT add explanations
- DO NOT add extra text
- Output must start with SELECT and end with ;
- Return ONLY SQL


Question:
{user_query}

SQL:
"""

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=200,
        )

        response = completion.choices[0].message.content

        sql = clean_sql(response)
        # sql = fix_table_names(sql)
        sql = validate_sql(sql)

        return sql

    except Exception as e:
        print("ERROR:", e)
        return "SELECT 1"