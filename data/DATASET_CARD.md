# India Salary Data 2026 sample

Fliar Research, copyright 2026 Fliar BI. Produced with the [Radar API](https://github.com/fliarbi/radar-api-mcp). The [original license](source/LICENSE.txt) is [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Preserve attribution and identify changes. The dataset is for noncommercial use under this license.

Original file `source/india_salary_benchmarks_2026_sample.csv` contains 12,958 postings. Its SHA-256 is bd6d4bb7741ef897a387422c12bd6092605b371442690b40af8ec4840e99d193.

The derivative `salary_data.csv` contains 6,620 rows. Preprocessing drops missing required fields, filters cities and experience bands, excludes interns and the other role family, removes nonpositive salary and duplicate posting IDs, normalizes Bengaluru and groups employer names. The advertised annual midpoint is divided by 12. Employer groups separate the splits. The model uses city, role family and experience band. The sample may underrepresent occupations and senior workers. It cannot establish actual take-home earnings.

City goal costs are separate illustrative inputs. The legacy directory preserves the earlier benchmark and historical comparison.
