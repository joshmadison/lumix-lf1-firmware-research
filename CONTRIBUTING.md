# Contributing

Contributions may include offline analysis, format documentation, and reproducible experiments. For each result, identify the camera model and firmware version, the input hash where appropriate, and the test conditions. Distinguish direct measurements, reference-model results, outside reports, and hypotheses. Report negative results with the tested inputs and assumptions.

## Publication hygiene

Keep vendor firmware, extracted resources, private or device-derived decryption keys, device serials and MAC addresses, owner EEPROM and calibration exports, raw USB captures, and identifying local paths out of commits. Keep test fixtures synthetic. Review generated JSON, logs, screenshots, and attachments for identifiers and proprietary bytes before sharing. Use relative paths in examples.

The [ignore rules](.gitignore) cover common export names and private data directories. Git continues tracking files already in its index. Review the staged diff and staged paths before committing. For a repository prepared for publication, check reachable history as well. Report sensitive files or notices that need review without sharing their contents.

Link to third-party projects by default. Before incorporating code, images, LUTs, or other assets, verify redistribution rights and retain the applicable license and attribution. The [MIT License](LICENSE) covers original project material. See the [environment documentation](env/README.md) for external tooling.

## Validation

```sh
python -m pip install -r requirements.txt
python -I -m unittest discover -s tests -v
```

Optional checks use locally supplied inputs. Do not commit those files. Keep original inputs immutable and write derived files to separate locations. Camera flashing, authentication bypass, hardware modification, and restoration of modified calibration are outside the research scope.
