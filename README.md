# ARIA: Automated Regional Impact Auditor

## Week 3 Assignment - Flood Risk Assessment for Emergency Shelters

### 🎯 Mission Brief
Develop a comprehensive Jupyter Notebook analysis workflow that uses **Water Resources Agency river data** to create multi-level warning buffer zones, combined with **Fire Agency shelter data** (government open platform CSV), to assess flood risk and shelter capacity gaps for each administrative region.

### 📊 Key Features
- **Multi-tier buffer analysis**: 500m (High), 1km (Medium), 2km (Low) risk zones
- **Capacity gap analysis**: Beyond simple spatial joins to answer real questions
- **Regional statistics**: Township-level risk assessment and capacity planning
- **Interactive & static visualizations**: Comprehensive risk communication tools
- **Professional infrastructure**: Environment variables, Git workflow, documentation

### 🚀 What's Different from Lab
- Lab: osmnx small data → Assignment: Full government datasets for real decision analysis
- Lab: Single 500m buffer → Assignment: Three-tier risk zones (500m/1km/2km)
- Lab: "Inside/outside" binary → Assignment: "Is capacity sufficient?" quantitative analysis

### 📁 Generated Deliverables
1. **ARIA.ipynb** - Complete analysis notebook with Markdown documentation
2. **shelter_risk_audit.json** - Shelter risk list (shelter_id, name, risk_level, capacity)
3. **ARIA_risk_map.html** - Interactive risk map
4. **ARIA_analysis_charts.png** - Static analysis visualizations
5. **ARIA_executive_summary.md** - Executive summary report

### 🔧 Setup Requirements
```bash
pip install geopandas folium mapclassify python-dotenv osmnx matplotlib seaborn
```

### 📋 Data Sources
- **River Data**: WRA River Polygons (EPSG:3826)
- **Shelter Data**: Fire Agency CSV from data.gov.tw/dataset/73242
- **Township Boundaries**: TGOS administrative boundaries

### ⚙️ Configuration
Environment variables in `.env`:
```
BUFFER_HIGH=500
BUFFER_MED=1000
BUFFER_LOW=2000
TARGET_COUNTY=臺北市
```

### 🎖️ Evaluation Criteria
- Data loading + cleaning + CRS handling (20%)
- Multi-buffer zones + spatial joins + risk classification (25%)
- Capacity gap analysis + regional statistics (20%)
- Risk map quality (interactive + static) (15%)
- Git workflow + .env + Markdown + AI diagnostic log (20%)

---

## 🧠 AI Diagnostic Log

### Issues Encountered & Solutions

#### 1. **ModuleNotFoundError in Jupyter**
**Problem**: geopandas and other packages installed via terminal but not found in notebook
**Root Cause**: Jupyter kernel using different Python environment
**Solution**: 
```python
!pip install geopandas shapely folium mapclassify matplotlib
```
Or restart kernel after installation

#### 2. **Unicode Encoding Issues**
**Problem**: CSV file encoding errors when loading shelter data
**Root Cause**: Taiwan government data often uses Big5 encoding
**Solution**:
```python
try:
    shelters_csv = pd.read_csv(SHELTER_CSV_PATH, encoding='utf-8')
except UnicodeDecodeError:
    shelters_csv = pd.read_csv(SHELTER_CSV_PATH, encoding='big5')
```

#### 3. **CRS Buffer Unit Trap**
**Problem**: Buffer calculations in degrees instead of meters
**Root Cause**: Forgetting to reproject to EPSG:3826 before buffering
**Lesson Learned**: Always check CRS before spatial operations

#### 4. **One-to-Many Spatial Join Issues**
**Problem**: Shelters appearing in multiple risk levels
**Root Cause**: Overlapping buffer zones
**Solution**: Process buffers in descending order (high → medium → low) and exclude already-assigned shelters

#### 5. **Missing Capacity Column**
**Problem**: Inconsistent column names across datasets
**Solution**: Implement flexible column detection:
```python
capacity_cols = [col for col in shelters.columns if '收容' in col or '容量' in col]
```

### Performance Optimizations
- Limit visualization to target county instead of all Taiwan
- Use `.head()` for quick data inspection
- Process spatial joins sequentially to avoid memory issues

### Data Quality Lessons
- Always validate coordinate ranges (Taiwan: 119-122°E, 21-26°N)
- Handle missing capacity data with median imputation
- Record data cleaning statistics for audit trail

---

## 🚀 Quick Start

1. **Download shelter data** from [data.gov.tw/dataset/73242](https://data.gov.tw/dataset/73242)
2. **Place CSV** in `data/避難收容處所.csv`
3. **Run ARIA.ipynb** cell by cell
4. **Check outputs** in `outputs/` folder

### 📞 Support
For issues with government data sources or analysis results, refer to the diagnostic log above or check the generated executive summary.

---

*"The buffer renders. The join completes. But is the city's shelter capacity enough to evacuate the flood zone?"*
