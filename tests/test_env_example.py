from pathlib import Path

ENV_EXAMPLE = Path(__file__).resolve().parents[1] / ".env.example"


def test_c9_env_example_has_an_empty_rubro_after_a_comment_with_an_example():
    lines = ENV_EXAMPLE.read_text(encoding="utf-8").splitlines()

    assert "RUBRO=" in lines
    previous = lines[lines.index("RUBRO=") - 1]
    assert previous.startswith("#")
    assert "RUBRO=panadería en Bogotá" in previous


def test_c7_env_example_names_the_six_countries_above_pais():
    lines = ENV_EXAMPLE.read_text(encoding="utf-8").splitlines()

    assert "PAIS=CO" in lines
    previous = lines[lines.index("PAIS=CO") - 1]
    assert previous.startswith("#")
    for code in ("CO", "PE", "CL", "VE", "AR", "MX"):
        assert code in previous
