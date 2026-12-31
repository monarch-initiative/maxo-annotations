SCHEMA = src/maxoa/schema/maxoa.yaml
TREATMENT = data/maxo-annotations.tsv
DIAGNOSTIC = data/poet/maxo_diagnostic_annotations.tsv
TMP = tmp
ONTOLOGIES = maxo hp mondo

.PHONY: validate validate-treatment validate-diagnostic validate-terms clean

# make -k validate runs every check even if one fails
validate: validate-treatment validate-diagnostic validate-terms

validate-treatment:
	linkml-validate -s $(SCHEMA) -C TreatmentAnnotation $(TREATMENT)

# linkml-validate cannot skip the '#' header lines of the diagnostic file
validate-diagnostic: $(TMP)/diagnostic.tsv
	linkml-validate -s $(SCHEMA) -C DiagnosticAnnotation $<

$(TMP)/diagnostic.tsv: $(DIAGNOSTIC) | $(TMP)
	grep -v '^#' $< > $@

validate-terms: $(patsubst %,$(TMP)/%.obo,$(ONTOLOGIES))
	status=0; for o in $^; do python src/maxoa/check_terms.py $$o $(TREATMENT) $(DIAGNOSTIC) || status=1; done; exit $$status

$(TMP)/%.obo: | $(TMP)
	curl -sSL -o $@ http://purl.obolibrary.org/obo/$*.obo

$(TMP)/maxoa.schema.json: $(SCHEMA) | $(TMP)
	gen-json-schema $< > $@

$(TMP):
	mkdir -p $@

clean:
	rm -rf $(TMP)
