"""Tiny helper: write test cases as JUnit XML. A case is (name, failure text or None)."""
import pathlib
import xml.etree.ElementTree as ET


def write(path, suite_name, cases):
    suite = ET.Element("testsuite", name=suite_name, tests=str(len(cases)),
                       failures=str(sum(1 for _, f in cases if f)))
    for name, failure in cases:
        tc = ET.SubElement(suite, "testcase", name=name)
        if failure:
            ET.SubElement(tc, "failure", message="failed").text = failure
    root = ET.Element("testsuites")
    root.append(suite)
    out = pathlib.Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
