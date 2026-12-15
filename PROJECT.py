#!/usr/bin/env python
# coding: utf-8

# In[16]:


#import our library
import pandas as pd
from pathlib import Path
from datetime import datetime


# In[17]:


#project path


BASE_DIR = Path.cwd().parent

RAW_FOLDER = BASE_DIR / "data" / "raw"
CLEAN_FOLDER = BASE_DIR / "data" / "cleaned"
COMBINE_FOLDER = BASE_DIR / "data" / "combined"
LOG_FOLDER = BASE_DIR / "data" / "logs"

#create folder if they dont exist 
RAW_FOLDER.mkdir(parents = True, exist_ok = True)
CLEAN_FOLDER.mkdir(parents = True, exist_ok = True)
COMBINE_FOLDER.mkdir(parents = True, exist_ok = True)
LOG_FOLDER.mkdir(parents = True, exist_ok = True)

MASTER_FILE = COMBINE_FOLDER / "master_data.csv"
PROCESSED_FILE = BASE_DIR / "processed_files.txt"


# In[18]:


#In[62]


# In[19]:


today = datetime.today()
today = today.strftime("%Y-%m-%d")

LOG_FILE = LOG_FOLDER/f'pipepline_{today}.log'
def log(message):
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    msg = f'[{time}]{message}'
    print(msg)
    with open(LOG_FILE, "a", encoding = "utf-8") as file:
        file.write(msg + "\n")




# In[20]:


#In[63]


# In[21]:


# load processed files 
if PROCESSED_FILE.exists():
    with open(PROCESSED_FILE, "r", encoding = "utf-8") as file:
        processed_files = set(file.read().splitlines())
else:
    processed_files = set()
processed_files


# In[22]:


#In[64]:


# In[30]:


#read files
all_files = list(RAW_FOLDER.glob("*.csv"))
new_files = [file for file in all_files if file not in processed_files]

if not new_files:
    log("no new files found")
    exit()
log(f'found{len(new_files)} new file(s)')   
#new files


# In[35]:


# Create Table
all_data = []

for file in new_files:
    df = pd.read_csv(file)
    all_data.append(df)


# In[37]:


all_data[19].info()


# In[38]:


all_data[19][['date','qty_sold']]
# all_data[19].iloc[3:6]
all_data[19]


# In[39]:


# Cleaning Our Data
cleaned_data = []
for file in new_files:
    try:

# for file in all_files:
        data = pd.read_csv(file)
    # Standardize column names
        data.columns = (
        data.columns
        .str.lower()
        .str.strip()
        .str.replace(" ", "_")
    )
    #  data.columns = [col.replace('_','').lower()
    # for col in data]

# Handling Missing Values
        before = len(data)
        data = data.dropna()
        after = len(data)
        log(f'Rows before removing missing values {before} and Rows after {after}')

    # Changing the Text in the Ware_Housing Region to Title case, sku_code to UpperCase, Product name & category as Title case
        data['warehouse_region'] = data['warehouse_region'].str.title()
        data['sku_code'] = data['sku_code'].str.upper()
        data['product_name'] = data['product_name'].str.title()
        data['category'] = data['category'].str.title()

    # Cleaning sku_code
        def fix_sku(d):
            part1 = d [0:3]
            part2 = d [-3:]
            final = part1 + '_'+ part2
            return final

        data.loc[:,'sku_code'] = data['sku_code'].apply(func=fix_sku)
        #fix the date 
        #data.loc[:; 'date'] = pd to determine(arg-data['date'], errors = 'raise', dayfirst = True, formart ='mixed)'
        data.loc [:, 'data-fixed']=pd.to_datetime(arg=data['date'], errors = 'coerce', dayfirst = True, format ='mixed')
        data.drop(columns = ['date'], inplace = True)
        data.rename(columns ={'date_fixed': 'date'}, inplace= True)

        cleaned_data.append(data)
    except Exception as error:
            log(f'error processing{file.name} {error}')


# In[40]:


cleaned_data[3]


# In[41]:


# Combine all data
new_data = pd.concat(cleaned_data, ignore_index = True)


# In[42]:


# Saving the cleaned data
daily_files = CLEAN_FOLDER/f'Cleaned_Data_{today}.csv'
new_data.to_csv(daily_files, index=False)

log('Cleaned Data has been saved')

new_data.info()


# In[43]:


# Create and save the master data
if MASTER_FILE.exists():
    master_data = pd.read_csv(MASTER_FILE)
    log(f'master file already exists, it contains {len(master_data)} rows')
else:
    master_data = new_data.copy()



# Remove duplicates
before = len(master_data)
master_data = master_data.drop_duplicates()
after = len(master_data)

log(f'We removed {before - after} duplicate rows')

# Save master_data to combined folder
master_data.to_csv(MASTER_FILE, index=False)

log('Master data saved')


# In[44]:


# Mark files as processed
with open(PROCESSED_FILE, 'a', encoding='utf-8') as file:
    for processed in new_files:
        file.write(processed.name + '\n')
log(f'Clean Pipe completed successfully')
log(f'Total master records: {len(master_data)}')


# In[ ]:




