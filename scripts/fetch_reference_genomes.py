import yaml
from Bio import Entrez, SeqIO, Seq
from dataclasses import dataclass
import click

# Set your email address (required by NCBI)
Entrez.email = "your_email@example.com"

InsdcAccession = str
SequenceName = str


@dataclass
class Config:
    references: dict[SequenceName, InsdcAccession]


def fetch_genbank_record(accession: str):
    with Entrez.efetch(
        db="nucleotide",
        id=accession,
        rettype="gb",
        retmode="text",
    ) as handle:
        return SeqIO.read(handle, "genbank")


def write_nucleotide_fasta(nt_out, ref_name: str, genbank_record) -> None:
    nt_record = SeqIO.SeqRecord(
        genbank_record.seq,
        id=ref_name,
        description="",
    )
    SeqIO.write(nt_record, nt_out, "fasta")


def write_protein_fastas(aa_out, ref_name: str, genbank_record) -> None:
    protein_id = 0
    for cds_feature in genbank_record.features:
        if cds_feature.type != "CDS":
            continue

        translation = cds_feature.qualifiers.get("translation", [])
        if not translation:
            continue

        protein_id += 1
        aa_seq = translation[0]

        SeqIO.write(
            SeqIO.SeqRecord(
                seq=Seq.Seq(aa_seq),
                id=f"{ref_name}|CDS{protein_id}",
                description="",
            ),
            aa_out,
            "fasta",
        )


def download_references(
    config, reference_nucleotides_file, reference_proteins_file
) -> None:
    with (
        open(reference_nucleotides_file, "w", encoding="utf-8") as nt_out,
        open(reference_proteins_file, "w", encoding="utf-8") as aa_out,
    ):
        for ref_name, accession in config.references.items():
            genbank_record = fetch_genbank_record(accession)

            write_nucleotide_fasta(nt_out, ref_name, genbank_record)
            write_protein_fastas(aa_out, ref_name, genbank_record)


@click.command()
@click.option("--config-file", required=True, type=click.Path(exists=True))
@click.option("--reference-nucleotides-file", required=False, type=click.Path())
@click.option("--reference-proteins-file", required=False, type=click.Path())
def main(config_file: str, reference_nucleotides_file, reference_proteins_file) -> None:
    with open(config_file, encoding="utf-8") as file:
        full_config = yaml.safe_load(file)
        relevant_config = {key: full_config[key] for key in Config.__annotations__}
        config = Config(**relevant_config)
    download_references(config, reference_nucleotides_file, reference_proteins_file)


if __name__ == "__main__":
    main()
