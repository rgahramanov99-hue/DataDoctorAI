import pandas as pd
from faker import Faker

fake = Faker()
data = []
for _ in range(50):  # generate number of rows
    data.append({
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.email(),
        "phone": fake.phone_number(),
        "company": fake.company(),
        "title": fake.job()
    })

df = pd.DataFrame(data)
df.to_csv("messy_salesforce_data.csv", index=False)
print("✅ Test CSV generated!")
