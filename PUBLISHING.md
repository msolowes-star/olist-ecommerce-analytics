# Portfolio publishing checklist
1. In your own GitHub account, create a new public repository named `olist-ecommerce-analytics` (or confirm intended visibility before publishing). Do not initialize conflicting README files.
2. Extract this ZIP. Before publishing, download your original .ipynb from Colab and add it to notebooks/ after checking for credentials, private source URLs and redistributable outputs. The original link is already in the README.
3. Review the README and the provided files. Keep raw data, row-level exports and databases out of public Git.
4. In GitHub choose Add file > Upload files, or use Git locally:
   ```bash
   git init
   git add .
   git commit -m "Add Olist e-commerce analytics portfolio"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/olist-ecommerce-analytics.git
   git push -u origin main
   ```
   Replace YOUR_USERNAME with your GitHub username. If a repository already exists, clone it or choose a different name rather than overwriting it.
5. On datascienceportfol.io, upload the cover, business findings, and model diagram from visualizations/. Add your verified repository URL and retain the original Colab link.
6. Generate the full Power BI exports by following the root README, build the report using powerbi/BUILD_GUIDE.md, validate, and publish only after reviewing data permissions. Then add the report link or visuals to your portfolio.
