# Paderborn source attribution and release boundary

The measurement data are from the **Paderborn University Bearing DataCenter**, Chair of Design and Drive Technology. Cite Christian Lessmeier, James Kuria Kimotho, Detmar Zimmer and Walter Sextro (2016), *PHM Society European Conference*, 3(1), DOI [10.36001/phme.2016.v3i1.1577](https://doi.org/10.36001/phme.2016.v3i1.1577).

Official data and terms: <https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter>.

Original archives: <https://groups.uni-paderborn.de/kat/BearingDataCenter/>.

The institution labels the **dataset CC BY-NC 4.0**. Preserve the attribution, source link, licence link <https://creativecommons.org/licenses/by-nc/4.0/>, and the noncommercial restriction when using or distributing source-derived data. The paper has its own publication licence; it does not replace the dataset licence.

The proposed compact research release contains the acquisition and analysis code, analysis lock, source metadata and hashes, a limited AR coefficient ledger, exact distance ledger, decisions and certificate witnesses. It omits the original raw MAT files and the original RAR archives. Raw files are reacquired from the institution using the supplied acquisition script. Do not apply a repository-wide code licence to the third-party measurements or these source-derived numerical files.

The transformation is documented: complete source signals are mean-centered; five least-squares autoregression coefficients per channel are rounded to integers at a factor of one million. All subsequently published distances, scores and decisions are calculated from those coefficients. This derived analysis is by project 56H5; it is not an original DataCenter result or an endorsement by the dataset authors.

An original source MAT file acquired by the script remains byte-identical to its verified RAR member. HTTP range extraction verifies each original member's declared CRC32, uncompressed length and saved SHA-256. It does not establish a SHA-256 for a complete RAR archive that was not downloaded.
