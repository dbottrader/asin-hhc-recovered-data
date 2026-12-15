# Source verification — ReceiptRegistry (Celo mainnet 42220)
Address 0xc8392E2523a8e425DcAB98DD28d33a4C0B8CcDEd
Deploy tx 0x3c7aea68df28ac5b97b1b8e448c07747fd398c74e14ebdb6840838633ab2ef1a
Compiler solc 0.8.26+commit.8a97fa7a · optimizer enabled, 200 runs · source file name in compilation: R.sol (content = contracts/ReceiptRegistry.sol) · license MIT · no constructor args, no libraries.
Proof done 2026-12-15: recompiling contracts/standard-json-input.json with
solc-js 0.8.26 yields creation bytecode byte-identical to deployment artifact;
deployed runtime metadata tail a264697066735822122064400a8c...081a0033 matches
Celoscan served bytecode. Anyone can recompute: npm i solc@0.8.26, compile the
standard-json input, compare.
Explorer submission (free): Blockscout celo.blockscout.com verify (no API key)
or Sourcify (chain 42220) with standard-json-input + metadata.json; Celoscan
needs Etherscan API key. Status at packaging: payload ready + match proven,
explorer badge submission pending (not claimed verified until explorer shows it).
