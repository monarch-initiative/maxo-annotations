.. _format:

========================
MAxO Annotations: Format 
========================



The
`maxo-annotations.tsv <https://github.com/monarch-initiative/maxo-annotations/blob/main/data/maxo-annotations.tsv>`_
file contains 15 columns separated by tabs (*TSV* format).

- disease_id
- disease_name
- source_id
- maxo_id
- maxo_name
- hpo_id
- relation
- evidence
- extension_id
- extension_name
- comment
- other
- author
- last_updated
- created

The `p2gx-schemas documentation <https://p2gx.github.io/p2gx-schemas/elements/classes/TreatmentAnnotation/>`_ describes each column.


Each row in the table specifies a medical action for the management of a specific clinical 
feature (HPO term) in the context of a specific disease. In some cases, the medical action can 
be said to treat the entire disease, in which case the disease_id (a Mondo term) is used instead 
of an HPO term.


The comment column contains free text with additional information about the annotation. The other column is
currently empty.


.. csv-table:: MAxO Annotations
   :file: _static/example_annots.csv
   :widths: 8,7,7,7,7,7,7,7,7,7,7,7,7,7,7
   :header-rows: 1
   :class: tight-table   



