Decision: owner_cleared
Spec: docs/design/DERIVED_DOCUMENTS.md @ 5207ebdc526cbb93dd992d1b5ab56b6caba3cf07
After run: 1859804723090f676757f6e04e8277ca35457816
Reason: Owner ruled 'Yes, add both first' after the final branch review's trial on the first host: v4 adds a required per-document exclude list (the walk took 16-30 s on that host, 1.6 s with node_modules/ and .git/ pruned) and un-escapes \\, \' and \" in captured labels (about 8 of 45 trial findings were escaped quotes). No further full run.
