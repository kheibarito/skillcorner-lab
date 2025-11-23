def test_import():
    import sc_lab
    assert hasattr(sc_lab, "__version__")
