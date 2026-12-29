# 端点

用于文献、存储记录、资助方与会议摘要查询的模板。全部于 2026年11月6日测试。服务会变更，因此当某一模板失败时，先查阅该服务的当前文档，再自行变通。

使用规范：

- 发送通用 User-Agent，且不附带个人联系方式。
- 在 E-utilities 调用之间暂停约半秒；在没有 API 密钥时，NCBI 允许每秒三次请求。
- 对失败的调用以递增等待时间重试。
- 在解析之前保存原始响应。

| 服务 | 用途 | 模板 |
| --- | --- | --- |
| PubMed 检索 | 某一检索式的记录 | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=<query>&retmode=json&retmax=400&sort=pub_date`。若需日期限制，加上 `&datetype=pdat&mindate=YYYY/MM/DD&maxdate=3000` |
| PubMed 概要 | 标题、期刊、日期与 DOI | `…/esummary.fcgi?db=pubmed&id=<pmid,pmid,…>&retmode=json` |
| PubMed 摘要正文 | 摘要文本 | `…/efetch.fcgi?db=pubmed&id=<pmids>&rettype=abstract&retmode=text` |
| Europe PMC 检索 | 记录、预印本与摘要 | `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=<query>&format=json&pageSize=300&resultType=lite`。获取摘要时使用 `resultType=core`。字段：`TITLE_ABS:`、`TITLE:`、`AUTH:"Surname AB"`、`DOI:"<doi>"`、`FIRST_PDATE:[YYYY-MM-DD TO YYYY-MM-DD]`、`SRC:PPR` |
| Europe PMC 全文 | 开放获取 PMC 文章的全文 | `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML` |
| Crossref | 参考文献元数据 | `https://api.crossref.org/works/<doi>`，或 `https://api.crossref.org/works?query.bibliographic=<title words>&rows=3` |
| OpenAlex | 关键词检索与作者著作 | `https://api.openalex.org/works?search=<words>&per-page=12&sort=publication_date:desc`。达到每日限额后返回 HTTP 429；改用 Europe PMC |
| bioRxiv | 预印本是否已发表 | `https://api.biorxiv.org/details/biorxiv/<doi>`。字段 `published` 保存期刊 DOI，或为 `NA` |
| NCBI BioProject | 存储说明、资助与机构 | esearch `db=bioproject&term=<accession>[Project Accession]`，然后 esummary `db=bioproject&id=<uid>&retmode=json`，然后 efetch `db=bioproject&id=<uid>&retmode=xml` |
| NCBI BioSample | 逐样本属性 | `…/efetch.fcgi?db=biosample&id=<biosample accession>&retmode=xml` |
| SRA 运行表 | 某一项目的运行 | `https://trace.ncbi.nlm.nih.gov/Traces/sra-db-be/runinfo?acc=<project accession>`（CSV） |
| SRA 读段 | 单次运行的 FASTQ | `https://trace.ncbi.nlm.nih.gov/Traces/sra-reads-be/fastq?acc=<run accession>`（质量值已简化） |
| ENA 运行表 | 运行、文件大小与样本标题 | `https://www.ebi.ac.uk/ena/portal/api/filereport?accession=<project accession>&result=read_run&fields=run_accession,sample_accession,sample_alias,sample_title,experiment_title,library_strategy,library_layout,instrument_model,read_count,fastq_bytes,fastq_ftp&format=tsv&limit=0` |
| ENA 研究检索 | 查找存储记录 | `https://www.ebi.ac.uk/ena/portal/api/search?result=study&query=<query>&fields=study_accession,secondary_study_accession,study_title&format=tsv&limit=60`。示例检索式：`study_title="*term*" AND description="*term*"` |
| NSF 资助项目 | 研究者、机构、成果报告与出版物 | `https://api.nsf.gov/services/v1/awards/<award id>.json?printFields=id,title,pdPIName,coPDPI,awardeeName,startDate,expDate,abstractText,projectOutComesReport,publicationResearch` |
| NSF 资助检索 | 合作方资助项目 | `https://api.nsf.gov/services/v1/awards.json?keyword="<award title>"&printFields=id,title,pdPIName,awardeeName` |
| AGU 摘要 | 以 JSON 返回的摘要文本与作者 | `https://studio.m-anage.com/agu/<meeting>/meetingapi.cgi/Paper/<paper id>`（键为 `Abstract`）。阅读页面 `…/meetingapp.cgi/Paper/<paper id>` 需要 JavaScript |
