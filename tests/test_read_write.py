#!/usr/bin/env python3

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pytest
from utility import assert_eq_files

from itaxotools.spart_parser import Spart

TEST_DATA_DIR = Path(__file__).parent / "data"


@dataclass
class ReadWriteTest:
    input: str
    output: str
    parser: Callable
    writer: Callable


test_data = [
    ReadWriteTest("simple.spart", "simple.xml", Spart.fromMatricial, Spart.toXML),
    ReadWriteTest("simple.xml", "simple.spart", Spart.fromXML, Spart.toMatricial),
    ReadWriteTest("concordances.xml", "concordances.xml", Spart.fromXML, Spart.toXML),
]


@pytest.mark.parametrize("test", test_data)
def test_read_write(test: ReadWriteTest, tmp_path: Path) -> None:
    input_path = TEST_DATA_DIR / test.input
    output_path = TEST_DATA_DIR / test.output
    test_path = tmp_path / test.output
    spart = test.parser(input_path)
    test.writer(spart, test_path)
    assert_eq_files(test_path, output_path)


@pytest.mark.parametrize("filename", ["simple.xml", "concordances.xml"])
def test_xml_date_whitespace(filename: str, tmp_path: Path) -> None:
    source = tmp_path / "input.xml"
    output = tmp_path / "output.xml"
    tree = ET.parse(TEST_DATA_DIR / filename)
    dates = tree.findall(".//date")
    expected = [date.text for date in dates]
    for date in dates:
        date.text = f" \t{date.text}\n "
    tree.write(source)

    Spart.fromXML(source).toXML(output)

    assert [date.text for date in ET.parse(output).findall(".//date")] == expected
