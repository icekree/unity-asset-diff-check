# Unity Asset Diff Check

Check that a build changed exactly the files or serialized objects you intended. Get JSON on stdout and an exit code for CI. ZIP mode uses only Python 3.12 and streams members without extracting files.

```sh
python example.py
python asset_diff.py builds/before.zip builds/after.zip --expect expected.json
python -m unittest
```

The example changes a single translation from Harbour to Harbor. Remove `--expect expected.json` to see the gate fail.

```json
{"mode":"zip","matches":true,"changes":{"added":[],"removed":[],"modified":["en/title.txt"]}}
```

An expectation file contains just the inner changes object. Omitted arrays default to empty. Both extra and missing changes fail. Exit **0** for a match, **1** for a mismatch, **2** for invalid input or a reader error. Without an expectation, only an empty diff passes.

## Optional Unity mode

```sh
python -m pip install -r requirements-unity.txt
python asset_diff.py before.assets after.assets --mode unity
```

This compares SHA-256 of raw object bytes returned by [UnityPy](https://github.com/K0lb3/UnityPy), keyed as `assetFileName:pathID:typeName`. Duplicate identities and empty object sets are rejected. Use trusted, self-contained inputs. A changed path ID can look like a removal and an addition. Results cover objects returned by the reader, not external resources, scene behavior or semantic equivalence. Unity mode is experimental and tested with synthetic object doubles. ZIP mode compares uncompressed bytes and member names, ignoring metadata, order and compression. Duplicate member names are rejected. Neither mode verifies signatures.

## 中文

用上面的命令生成两份原创示例包，核验只有指定翻译文件发生变化。预期清单支持 added、removed、modified，漏改和多改都会失败。退出码 0 表示符合预期，1 表示差异不符，2 表示输入或读取异常。可选 Unity 模式只比较读取到的对象原始字节，尚未使用真实工程做兼容性验证。

MIT · [License](LICENSE)
