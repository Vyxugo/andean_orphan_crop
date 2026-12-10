# Registros excluidos tras la re-revisión del screening (7)

Fecha: 2026-12-08. Fuente: `files/datos_unidos.csv` (versión de git HEAD, 160 registros por especie / 157 documentos).
Resultado: `files/datos_unidos_v2.csv` (153 registros por especie / 150 documentos) y `files/biblioshiny/scopus_10_cultivos_v2.csv` (para Biblioshiny).

## Criterios de inclusión del manuscrito (Sección 2.1.1)

- **C1:** el estudio aborda al menos una de las 11 especies estudiadas.
- **C2:** evalúa colecciones de germoplasma, accesiones, variedades locales, cultivares o materiales genéticos.
- **C3:** se centra en la caracterización (fenotípica, morfológica, agronómica, fisiológica, bioquímica o molecular) de la diversidad genética.
- **C4:** reporta metodologías, descriptores o herramientas para caracterizar, conservar o usar la variabilidad genética.

## Causa del problema

Las ecuaciones buscaron el binomio sin comillas en TITLE-ABS-KEY. Scopus agrega keywords de indexación automáticas (p. ej., *Amaranthus caudatus* en artículos sobre otras especies del género), por lo que se recuperaron registros donde la especie objetivo solo figura en esas keywords y no en el título ni en el resumen.

## Efecto en los conteos

| | Antes | Después |
|---|---|---|
| Registros por especie | 160 | 153 |
| Documentos (sin duplicados) | 157 | 150 |
| Excluidos en screening | 41 | 48 |
| Kiwicha | 27 | 22 |
| Arracacha | 6 | 5 |
| Oca | 8 | 7 |

Nota: el artículo de *A. tricolor* (80 citas) es el que no aparecía en la Tabla 2 aunque estaba en el corpus.

## Relación con los revisores

- **R3-C02 (d):** pide el motivo de cada exclusión en una tabla suplementaria → estos 7 se agregan a la Tabla S9.
- **R3-C02 (sintaxis):** señala que no se indica si el binomio se buscó como frase; esta es justamente la consecuencia.
- **R2-C08/C10:** *Solanum tuberosum* en keywords y mapa temático; proviene en parte del artículo del virus T de la papa.

Texto sugerido para la respuesta:

> While preparing the list of excluded records requested by the reviewer (R3-C02d), we re-screened the corpus and found that the unquoted binomial search had retrieved records in which the target species appeared only among the Scopus index keywords. Seven of these records did not meet the inclusion criteria stated in Section 2.1.1 and were excluded (Table S9). This correction improves the precision of the corpus, while the sensitivity search (Table S8) addresses its completeness.

## Detalle de cada registro

### 1. [Arracacha] Opportunities and challenges to improve a public research program in plant breeding and enhance underutilized plant genetic resources in the tropics

- **Año / revista:** 2021, Genes
- **DOI:** 10.3390/genes12101584
- **Citas:** 7
- **Criterio no cumplido:** C1, C2, C3, C4
- **Motivo:** Encuesta y análisis de redes a 52 investigadores de Agrosavia (Colombia); no estudia arracacha ni germoplasma.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** The American tropics are hotspots of wild and domesticated plant biodiversity, which is still underutilized by breeding programs despite being conserved at regional gene banks. The improvement of those programs depends on long-term public funds and the maintenance of specialized staff. Unfortunately, financial ups and downs complicate staff connectivity and their research impact. Between 2000 and 2010, Agrosavia (Corporación Colombiana de Investigación Agropecuaria) dramatically decreased its public financial support. In 2017, we surveyed all 52 researchers from Agrosavia involved in plant breeding and plant genetic resource programs to examine the effect of decimating funds in the last ten years. We hypothesized that the staff dedicated to plant breeding still suffer a strong fragmentation and low connectivity. As we expected, the social network among researchers is weak. The top ten central leaders are predominantly males with an M.Sc. degree but have significant experience in the area. The staff has experience in 31 tropical crops, and 17 are on the list of underutilized species. Moreover, although 26 of these crops are in the national germplasm bank, this has not been the primary source for their breeding programs. We proposed five principles to improve connectivity among teams and research impact: (1) The promotion of internal discussion about gender gaps and generation shifts to design indicators to monitor and decrease this disparity over time. (2) The construction of long-term initiatives and synergies with the Colombian government to support the local production of food security crops independent of market trends. (3) Better collaboration between the National Plant Germplasm Bank and plant breeding researchers. (4) A concerted priority list of species (especially those neglected or underutilized) and external institutions to better focus the collaborative efforts in research using public funds. (5) Better spaces for the design of projects among researchers and training programs in new technologies. These principles could also apply in other tropical countries with public plant breeding research programs facing similar challenges. © 2021 by the authors. Licensee MDPI, Basel, Switzerland.

### 2. [Kiwicha] Genetic diversity analysis of amaranth (Amaranthus cruentus) germplasm collection by RAPD

- **Año / revista:** 2003, Biologia - Section Botany
- **DOI:** NA
- **Citas:** 8
- **Criterio no cumplido:** C1
- **Motivo:** Estudia solo 7 genotipos de Amaranthus cruentus; A. caudatus no se analiza.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** Genetic diversity analysis of seven amaranth (Amaranthus cruentus L.) genotypes (Ames 1959 RRC 1, PI 566896 Komo, PI 511719 Niqua alegria chang, PI 511876 Huatle, PI 527567 IZ 32, PI 604558 Mapes 821, PI 612169 Tibet Yellow) was performed using random amplified polymorphic DNA (RAPD) method with twelve random primers under optimized conditions. A total of 86 fragments was generated by the twelve primers, with an average of 5.5 fragments per primer. Out of 86 amplified fragments, 66 fragments showed polymorphism among seven genotypes of amaranth (Amaranthus cruentus L.), which represents 76.7% polymorphism). The genetic similarities ranged from 52.0% (PI 511876 Huatle and PI 604558 Mapes 821) to 93.5% (Ames 1959 RRC 1 and PI 527567 IZ 32). According to the genetic distance data and UPGMA dendrogram, PI 511876 Huatle is the most diverse genotype and distinguishable with all primers used in the study.

### 3. [Kiwicha] Selection of traditional crops for improved drought tolerance in leafy amaranth: Moving towards sustainable food supply

- **Año / revista:** 2007, Acta Horticulturae
- **DOI:** 10.17660/ActaHortic.2007.752.46
- **Citas:** 6
- **Criterio no cumplido:** C1
- **Motivo:** Tamizado de tolerancia a sequía en amarantos de hoja de Sudáfrica; no menciona A. caudatus en título ni resumen.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** The germplasm of 33 amaranth collections from different local communities in South Africa, as well as a few promising imported amaranth collections were subjected to various screening methods to determine the levels and traits of drought tolerance. Plants use different mechanisms to cope with changes in the abiotic environment, including cellular, developmental as well as biochemical traits. The different screening techniques for drought tolerance that were selected include turgor maintenance (relative water content (RWC) and leaf area (LA)), osmoprotection (proline production), plant productivity (chlorophyll fluorescence during photosynthesis) and early drought tolerance. The five most drought tolerant species were identified and are currently being introduced to several communities in South Africa. This forms part of a project that will contribute to the development of improved traditional crops for food production and quality for subsistence farmers in areas with low precipitation or variable rainfall patterns.

### 4. [Kiwicha] Adoption of improved amaranth varieties and good agricultural practices in East Africa

- **Año / revista:** 2019, Land Use Policy
- **DOI:** 10.1016/j.landusepol.2019.02.002
- **Citas:** 59
- **Criterio no cumplido:** C1, C3, C4
- **Motivo:** Estudio socioeconómico de adopción de variedades mejoradas de amaranto en Kenia y Tanzania; no caracteriza germoplasma.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** This study quantifies the adoption of improved amaranth varieties in Kenya and Tanzania, and the extent to which these result from international vegetable breeding research conducted by the World Vegetable Center (WorldVeg) and partners. The study used expert elicitation and a questionnaire survey among vegetable seed producers. Nine expert panels were conducted involving 123 local experts. The results show that improved amaranth varieties were planted on 51% of the planted area in Kenya and 70% in Tanzania. Improved varieties were planted on 17,502 ha and reached 404 thousand smallholder farmers. WorldVeg is the main source of improved varieties, reaching 231 thousand farm households in Kenya and Tanzania. Seed companies sold 2.9 tons of amaranth seed in 2016 and 59% of this was WorldVeg-based germplasm. Opportunities exist to improve amaranth production through the development and promotion of better varieties (particularly resistance to white rust and leaf spot) and good agronomic practices (particularly the use of certified seed, mineral fertilizers, seed treatment and nurseries). Investment in amaranth research and development will contribute to better livelihoods and better nutrition in sub-Saharan Africa. © 2019 The Authors

### 5. [Kiwicha] The in vitro phytotoxicity of culture filtrates of Fusarium oxysporum to five genotypes of Amaranthus hybridus

- **Año / revista:** 2002, Euphytica
- **DOI:** 10.1023/A:1019980600219
- **Citas:** 13
- **Criterio no cumplido:** C1, C3
- **Motivo:** Ensayo de fitotoxicidad de Fusarium oxysporum en 5 variedades de Amaranthus hybridus; no estudia A. caudatus ni caracteriza diversidad genética.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** Stem decay and root rot of Amaranthus hybridus, caused by Fusarium oxysporum is a serious threat to the commercial production of this crop in South Africa. Five Amaranthus hybridus varieties were examined in vitro for sensitivity to a culture filtrate of Fusarium oxysporum. The phytotoxicity of the culture filtrate was assessed for its inhibitory effect on callus and seeding root growth, as well as on the viability of callus cells. The five varieties exhibited a significant amount of variation in response to the culture filtrate of the pathogen. Variety 17 was the most sensitive variety in each bioassay, whereas variety 20 displayed least sensitivity to the culture filtrate. Callus of variety 20 grew well in the presence of concentrations of culture filtrate that were toxic to another four varieties and the percentage mortality of callus cells after exposure to the filtrate was also the lowest of the five varieties. Root growth of variety 20 was also least affected by exposure to the culture filtrate for up to 6 days. To our knowledge, the presence of resistance in germplasm of A. hybridus to culture filtrates of F. oxysporum has not been demonstrated before. The present study is therefore of significant value to breeding programs aimed at speedily finding amaranth cultivars that are resistant to this important pathogen.

### 6. [Kiwicha] Diversity in phenotypic and nutritional traits in vegetable amaranth (Amaranthus tricolor), a nutritionally underutilised crop

- **Año / revista:** 2010, Journal of the Science of Food and Agriculture
- **DOI:** 10.1002/jsfa.3797
- **Citas:** 80
- **Criterio no cumplido:** C1
- **Motivo:** Estudia 39 líneas de Amaranthus tricolor (amaranto de hoja); A. caudatus no se analiza.
- **Dónde aparece la especie objetivo:** keywords de índice (Scopus)

**Resumen (Scopus):** BACKGROUND: Assessment of genetic diversity in a crop-breeding programme helps in the identification of diverse parental combinations to create segregating progenies with maximum genetic variability and facilitates introgression of desirable genes from diverse germplasm into the available genetic base. RESULTS: In the present study, 39 strains of vegetable amaranth (Amaranthus tricolor) were evaluated for eight morphological and seven quality traits for two test seasons to study the extent of genetic divergence among the strains. Multivariate analysis showed that the first four principal components contributed 67.55% of the variability. Cluster analysis grouped the strains into six clusters that displayed a wide range of diversity for most of the traits. CONCLUSION: Cluster analysis has proved to be an effective method in grouping strains that may facilitate effective management and utilisation in crop-breeding programmes. The diverse strains falling in different clusters were identified, which can be utilised in different hybridisation programmes to develop high-foliage-yielding varieties rich in nutritional components. © 2009 Society of Chemical Industry.

### 7. [Oca] Other natural hosts of potato virus T

- **Año / revista:** 2000, Plant Disease
- **DOI:** 10.1094/PDIS.2000.84.7.736
- **Citas:** 5
- **Criterio no cumplido:** C3
- **Motivo:** Detección e incidencia del virus T de la papa en accesiones de oca, olluco y mashua; no caracteriza diversidad genética.
- **Dónde aparece la especie objetivo:** resumen; keywords de índice (Scopus)

**Resumen (Scopus):** Potato virus T (PVT), a member of the genus Trichovirus, was isolated from leaves of naturally infected ulluco (Ullucus tuberosus), oca (Oxalis tuberosa), and mashua (Tropaeolum tuberosum). These Andean tuber crops are often grown in small plots in association with potato (Solanum tuberosum) in the Peruvian highlands. PVT isolates from ulluco, oca, mashua, and potato infected virus-free ulluco, oca, and potato genotypes by mechanical inoculation. The incidence of PVT in mashua, oca, and ulluco accessions from the International Potato Center (CIP) in vitro germplasm bank was less than 10%. A polymerase chain reaction (PCR) product of approximately 330 bp was obtained from each of the four isolates using primers designed from the published PVT sequence. Restriction enzyme digestions of the PCR product did not demonstrate variability.
