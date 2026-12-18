"""Build a randomly initialized CP8 architecture reference.

This script DOES NOT create the trained CP8 model. It only verifies that the
published architecture can be instantiated with Hugging Face Transformers.
"""

from pathlib import Path

from transformers import GPT2Config, GPT2LMHeadModel


def main() -> None:
    root = Path(__file__).resolve().parent
    config = GPT2Config.from_json_file(str(root / "config.json"))
    model = GPT2LMHeadModel(config)

    parameter_count = sum(parameter.numel() for parameter in model.parameters())
    output_dir = root / "cp8-reference-init"
    output_dir.mkdir(exist_ok=True)

    model.save_pretrained(output_dir, safe_serialization=True)
    config.save_pretrained(output_dir)

    notice = (
        "UNTRAINED REFERENCE INITIALIZATION\n"
        "These randomly initialized weights verify architecture construction only.\n"
        "They are not the trained CP8 model and must not be represented as such.\n"
        f"Parameter count: {parameter_count:,}\n"
    )
    (output_dir / "UNTRAINED_NOTICE.txt").write_text(notice, encoding="utf-8")

    print(notice)
    print(f"Saved to: {output_dir}")


if __name__ == "__main__":
    main()
