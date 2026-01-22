rule fetch_references:
    input:
        config="config/reference_genomes.yml",
    output:
        reference_fasta="data/reference_genomes.fasta",
        reference_proteins="data/reference_proteins.fasta",
    shell:
        """
        python3 scripts/fetch_reference_genomes.py \
            --references {input.config}
        """


rule make_diamond_db:
    input:
        reference_fasta="data/reference_proteins.fasta",
    output:
        diamond_db="data/diamond.dmnd",
    shell:
        """
        diamond makedb \
            --in {input.reference_fasta} \
            -d {output.diamond_db}
        """
