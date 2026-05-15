from openindexability.utils.urls import (
    base_origin,
    normalize_url,
    same_host,
    same_url,
)


def test_normalize_lowercases_scheme_and_host():
    assert normalize_url("HTTPS://Example.COM/Path") == "https://example.com/Path"


def test_normalize_strips_trailing_slash_but_keeps_root():
    assert normalize_url("https://example.com/about/") == "https://example.com/about"
    assert normalize_url("https://example.com/") == "https://example.com/"
    assert normalize_url("https://example.com") == "https://example.com/"


def test_normalize_drops_fragment_and_default_port():
    assert normalize_url("https://example.com:443/p#frag") == "https://example.com/p"
    assert normalize_url("http://example.com:80/p") == "http://example.com/p"


def test_normalize_sorts_query():
    assert normalize_url("https://e.com/p?b=2&a=1") == "https://e.com/p?a=1&b=2"


def test_same_url_and_host():
    assert same_url("https://e.com/a/", "https://e.com/a")
    assert not same_url("https://e.com/a", "https://e.com/b")
    assert same_host("https://e.com/a", "http://e.com/b")
    assert not same_host("https://e.com/a", "https://other.com/b")
    assert not same_url(None, "https://e.com/a")


def test_base_origin():
    assert base_origin("https://e.com/a/b?c=1") == "https://e.com"
