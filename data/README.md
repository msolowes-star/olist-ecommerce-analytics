# Data
The source is the Brazilian E-Commerce Public Dataset by Olist:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Download and extract the nine CSVs to `data/raw/` or point the pipeline to the extracted folder. The notebook originally loaded 99,441 orders in 2016–2018. The archive may have nested CSV paths; the script locates exact filenames recursively and rejects ambiguous matches.

The original data and notebook are not redistributed here. Review the source dataset's terms before redistributing raw data. The original public notebook is linked in the root README.

`reported_results/` contains small aggregate snapshots transcribed from saved Colab outputs (not independently recalculated). `generated/` is created after the pipeline runs and is excluded from Git by default because it contains row-level pseudonymous identifiers. Do not publish those rows unless the dataset terms and privacy requirements permit it.
