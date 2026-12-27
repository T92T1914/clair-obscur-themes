# Verify an extracted portable preview

The preview works offline by opening `index.html`. Python is optional. Use the
included verifier when you want to check whether a copied or extracted directory
still matches its included `site-manifest.json` and see named discrepancies.

## Run the check

Install or select Python 3.11 or later. No themeforge package, browser automation,
Git checkout or third party dependency is needed. Keep the complete extracted kit
together, including the verifier and manifest. From its directory, run:

```text
python -I -S -B "verify_preview.py" "."
```

You can also select another extracted copy. Quote paths that contain spaces:

```text
python -I -S -B "path to verifier/verify_preview.py" "path to extracted kit"
```

The command reads the selected directory. It does not execute its theme files or
source archive, fetch URLs, extract archives, repair files or change settings. It
does not write into the kit or create bytecode. A separately retained verifier can
check an older portable kit with the supported schema even if that kit predates
the included verifier and this guide. A published preview directory has a
different distribution manifest and is refused.

## Read the result

| Exit | Result |
| --- | --- |
| 0 | Completed comparison with no discrepancies. |
| 1 | Completed comparison with missing, changed or extra entries. |
| 2 | Invalid arguments, unsupported manifest or entries, or a content limit. |
| 3 | A read, permission, changing file or output failure prevented completion. |
| 130 | Interrupted without a completed verdict. |

A completed report names expected file and directory counts, identifies the
observed manifest bytes by SHA-256, and labels its source revision and state as
stored claims. Discrepancies appear in this order: missing files, missing
directories, changed files, extra files and extra directories. Paths within each
group are sorted by UTF-8 bytes and quoted as JSON strings. Changed files show
both declared and observed hashes. Comparisons preserve literal spelling. A
stable rename that changes only case can produce missing and extra entries.

An unexpected empty directory or a metadata file created by the OS counts as an extra.
A file where a directory was expected produces the corresponding missing and
extra entries. The command never removes extras. Keep your original download and
working copy. If you need a complete replacement, obtain and extract a new kit
into a separate directory, then compare that copy.

Refusals and incomplete checks write a contextual error to stderr and no verdict
to stdout before output begins. A failing output stream may already have emitted
part of the report. Those bytes cannot be retracted and are not a completed
verdict. `-h` and `--help` only display usage and do not inspect a kit.

## Supported content and limits

The verifier supports schema 2 from `clair-obscur-preview` with distribution
`portable-kit`. Its inventory consists of every declared regular file, the
unhashed `site-manifest.json`, and the directories derived from their paths. The
manifest is parsed and rechecked, but has no recorded hash of itself. Hashes describe
opaque file bytes, including `source.zip`. Nested archives are not inspected.

The command refuses duplicate JSON keys, unsupported metadata, unsafe paths,
case insensitive path collisions, links, reparse points and nonregular entries.
Relative member paths have at most 240 ASCII characters and eight components.
Windows device names, parent traversal and file/directory prefix conflicts are
unsupported. These rules also apply to extra entries before any content is read.

The read allowance is now 40,042,496 bytes. It rose from 39,976,960 bytes by one 65,536 byte chunk, because the kit packed from a draft on top of e5b83be, with artwork 0.34.0 and 49 more app drawings with their sources, needed 39,994,253 bytes, 17,293 over the former allowance. The other limits are unchanged.

Artwork 0.34.0 set the declaration and entry limits. The 0.33.0 archive stays beside the new one, which adds one file to the kit, so the declaration limit rose from 703 to 704 and the entry limit from 731 to 732, with four ordinary extra reporting slots left. The read allowance rose at that step from 38,731,776 to 39,976,960 bytes, the next 65,536 byte chunk above the 39,932,941 bytes that a draft of the new artwork on top of e5b83be needed. The draft's manifest was 72,963 bytes, under the 73,728 byte limit. The manifest, member, chunk and report limits did not change, and neither did the path, link, depth, stability and discrepancy checks.

The read allowance before that was 38,731,776 bytes. It rose from 38,666,240 bytes by one 65,536 byte chunk, because the kit packed with the headless VS Code check, four evidence rows, the design token page, two batches of icon redraws and the draft of a third on top of 1260f7d needed 38,669,408 bytes, 3,168 over the former allowance. Before that it rose from 38,600,704 bytes by one more 65,536 byte chunk, because the kit packed with the gray terminal schemes and the Neovim colorschemes on top of 59c8e54 needed 38,610,591 bytes, 9,887 over the former allowance. Before that it rose from 38,535,168 bytes by one 65,536 byte chunk to restore headroom, because the kit packed from a7ec44b needed 38,528,999 bytes and left 6,169, too little for the next source or documentation change. The other limits stayed the same at those three steps.

VS Code 0.2.0 joined the release build with five files: the extracted extension's `package.json`, `LICENSE.txt` and two theme files, and its VSIX. The kit carries each of them under `downloads`, beside the larger generator source in source.zip. The kit built from 65c7816 with this change applied contained 704 regular files and 23 directories, for 727 entries, with 703 declarations, a 72,824 byte manifest, a 4,344,606 byte source.zip and 38,266,853 declared payload bytes. Payload plus both manifest reads and EOF and final manifest admission require 38,412,503 bytes. The included verifier at the former limits refused it at the 724 entry limit, before any content was read. The declaration limit matched the measured 703. The entry limit, 731, kept four ordinary extra reporting slots. The manifest limit rose by one KiB to 73,728 bytes, which left 904 bytes for longer revision labels and later entries. The read allowance rounded the measured minimum to the next 65,536 byte chunk, 38,469,632, and added one more chunk of headroom as the previous update did, for 38,535,168 bytes. The unmodified included verifier compared that kit at these limits and exited 0 with 122,665 bytes left. These measurements precede the final commit, so the final regenerated kit needs its own ordinary comparison. The 8,388,608 byte member, 65,536 byte chunk and 262,144 byte report limits remain unchanged, together with path, link, depth, stability and discrepancy handling.

The watch integration since 0.12.0 preserves the artwork inventory and includes complete dial resources plus the matched native comparison PNGs/provenance in source.zip. Before VS Code joined the build, the aggregate read allowance was 38,338,560 bytes. It rose from 38,273,024 bytes by one 65,536 byte chunk to restore headroom, because the kit built at 6246747 measured 38,251,919 bytes read with 21,105 bytes left, so one more documentation section could have stopped the unit suite. The earlier rise, from 38,207,488 bytes to 38,273,024 bytes, came when the README figure began naming the watch face and the apps, because the larger figure files are read twice, once as served files and once inside source.zip. The 698 declaration, 724 entry, 72,704 byte manifest, 8,388,608 byte member, 65,536 byte chunk and 262,144 byte report limits were unchanged at that step, together with path, link, depth, stability and discrepancy handling.

The kit built at the figure commit 3f9bdaeb7f761388895bd1de2e5abd59c5ddeb85 measured as follows. It contained 699 regular files and 21 directories, with a 72,241 byte manifest, a 4,240,864 byte source.zip and 38,080,985 declared payload bytes. Payload plus both manifest reads totals 38,225,467 bytes. EOF and final manifest admission require 38,225,469. That exceeds the earlier 38,207,488 byte allowance, and the next 65,536 byte boundary above it is 38,273,024, so the allowance stays at that value. Its included verifier exited 0 at that allowance with 47,555 bytes of headroom. A manifest at its 72,704 byte limit would add 926 bytes of reads, which still fits. Later prose changes move the total by a few hundred bytes.

The final kit from before the capacity update used the supported synthetic 64 character modified revision label. It contained 699 regular files, 698 declarations and 21 directories, for 720 entries. Its manifest was 72,268 bytes, source.zip was 4,177,212 bytes and declared payload was 38,001,685 bytes. Payload plus both manifest reads totals 38,146,221 bytes. EOF and final manifest admission require 38,146,223. Its actual included verifier exited 2 with an aggregate limit refusal at 38,010,880 bytes. Rounding the measured minimum to the next 65,536 byte boundary gives 38,207,488. This is a finite composition allowance, not a removal of the guard. The exact final kit still needs its own included verifier acceptance, with changed, missing and extra controls kept separate. The synthetic label is not a publication identity.

The earlier measurement of dial resources only required 37,991,968 aggregate bytes and exceeded the previous 37,814,272 byte cap. Its first rounded allowance was 38,010,880. A later candidate from before the native comparison images actually passed its included verifier at that allowance with 3,837 bytes of headroom. Adding the reviewed native comparison and final source documentation produced the retained refusal above. Earlier measurements and failures remain historical rather than being relabeled as the current kit.

The earlier artwork 0.33.0 preview preserves the complete 0.32.0 archive and all earlier collections. The combined source at that stage, including watch face 0.9.0 and the Android lifecycle regression, had finite allowances of 698 declared hashes, 724 entries excluding the root, and 37,814,272 returned read bytes. The 72,704 byte manifest, 8,388,608 byte member, 65,536 byte chunk and 262,144 byte report limits remain unchanged, as do path, link, depth and stability checks.

The measured 0.33.0 kit from before the capacity update contained 699 regular files and 21 directories, giving 720 entries and 698 declared hashes. Its ordinary working source manifest was 72,244 bytes, with 37,605,309 payload bytes. A separate synthetic 64 character modified revision label, used only to measure size, required 37,749,895 aggregate bytes including the two manifest reads and EOF admission. The first intact composition was refused at the former 697 declaration limit. After final source and guide integration, both remeasured kits were also refused at the first rounded aggregate limit. The maximum label manifest was 72,268 bytes and its payload was 37,605,357 bytes. The declaration cap increases by one, the entry cap retains four ordinary extra reporting slots, and the read cap rounds that measured minimum to the next 65,536 byte chunk. The synthetic label is not a publication identity. Final rebuilt kits require ordinary included CLI acceptance without scalar overrides and separate changed, missing and extra file checks.

The retained artwork 0.32.0 preview preserves the complete 0.31.0 archive and all earlier collections. The combined current source, including watch face 0.9.0, has finite allowances of 697 declared hashes, 723 entries excluding the root, and 36,372,480 returned read bytes. The 72,704 byte manifest, 8,388,608 byte member, 65,536 byte chunk and 262,144 byte report limits remain unchanged, as do path, link, depth and stability checks.

The measured composition from before the capacity update contained 698 regular files, 21 directories and 719 entries, with 697 declared hashes covering 36,073,527 payload bytes. Its 72,129 byte manifest remained within the existing cap. The included 0.31 verifier refused the actual kit at its 696 declaration limit. A scalar only diagnostic then completed the comparison. The measured payload and two manifest reads require 36,217,787 bytes including EOF and final manifest admission. Rounding that minimum to the next read chunk gives 36,241,408 bytes. The entry limit preserves four ordinary extra reporting slots. Final acceptance still requires the unmodified included verifier to compare the actual final kit, including changed, missing and extra file controls. The diagnostic is not that acceptance.

Integrating the larger 0.8.0 watch source, tests and qualification guide grew the current source snapshot without adding a distribution file. The actual combined kit still had 697 declared hashes and 719 entries, with 36,120,654 payload bytes and a 72,126 byte manifest. Its unmodified included verifier refused the former 36,241,408 byte aggregate cap. The measured payload plus two manifest reads and EOF admission requires 36,264,908 bytes. The next 65,536 byte chunk is 36,306,944. Only that aggregate scalar changes for the watch integration. All other limits and path, link, depth, stability and discrepancy behavior remain intact. The final regenerated kit needs its own ordinary included CLI acceptance, separate from this pre correction measurement.

The 0.9.0 watch source and tests grew the source archive by 48,803 bytes in the next measured composition. The ordinary kit required 36,315,591 read bytes, while the supported 64 character revision label required 36,315,687. Both intact kits had valid declared hashes and the same inventory, but the unchanged included verifier refused them at the former 36,306,944 byte aggregate limit. One additional 65,536 byte chunk raises only that limit to 36,372,480. The exact last byte and one byte over boundary checks remain, together with the earlier reserve, final manifest, path, link, stability and discrepancy controls. These measurements precede final source and guide updates. The final regenerated kits must pass their included verifier without scalar overrides, with changed, missing and extra file controls checked separately.

The retained artwork 0.31.0 preview preserves the complete 0.30.0 archive and all earlier collections. Its finite allowances were 696 declared hashes, 722 entries excluding the root, and 34,865,152 returned read bytes.

The composition from before the capacity update measured 697 regular files, 21 directories and 718 entries, with 696 declared hashes covering 34,675,883 payload bytes. Its 72,014 byte manifest stayed within the existing cap. The old included verifier refused the actual kit at its 695 declaration limit. A separate scalar only diagnostic returned 34,819,911 read bytes, requiring 34,819,913 bytes including EOF and final manifest admission. Rounding that observed minimum to the next read chunk gives 34,865,152 bytes. The entry limit retains four ordinary extra reporting slots. Final acceptance still requires an ordinary comparison through the final included verifier, without diagnostic overrides.

The retained artwork 0.30.0 preview retains the complete 0.29.0 SVG archive, all earlier collections, Keyboard Companion 0.1.0 and the existing appearance/mechanism files. Its finite allowances are:

| Limit | Value |
| --- | --- |
| Manifest | 72,704 bytes |
| Declared hashes | 695 |
| Expected or observed files and directories | 721, excluding the root |
| Each declared member | 8,388,608 bytes |
| Total returned read bytes, including both manifest reads | 33,423,360 bytes |
| Read chunk | At most 65,536 bytes |
| Complete stdout report, including LF newlines | 262,144 bytes |

The measured 0.30.0 composition from before finalization had 696 regular files, 21 directories and 717 entries. Its 695 declared hashes covered 33,217,447 payload bytes. The manifest was 71,899 bytes and the largest member was the 3,516,202 byte source archive. The retained 0.29 verifier refused the kit at its 694 declaration limit. A scalar only capacity diagnostic returned 33,361,245 bytes, requiring 33,361,247 bytes including EOF and final manifest admission. Rounding that measured minimum to the next read chunk gives 33,423,360 bytes. The entry cap retains four ordinary extra diagnostic slots. This diagnostic does not replace a final ordinary comparison through the final included verifier. Manifest, member, chunk, report, path, link, depth and stability guards remain unchanged.

The following 0.29.0 capacity record remains historical, with its earlier 694 declaration, 720 entry and 31,784,960 byte allowances.

The actual source composition before this cap/test/guide update measured 695
regular files, 21 directories and 716 entries. Its 694 declared hashes included
31,617,826 payload bytes. The manifest measured 71,784 bytes, and an instrumented
ordinary comparison returned 31,761,394 bytes across content and both manifest
reads. EOF and final manifest admission require two further bytes, giving a
31,761,396 byte minimum. The largest member was the 3,334,208 byte current source
archive. These are measurements of that source composition, not the final frozen
archive or a published consumer.

The retained PR84 verifier refused that actual kit at its 693 declaration limit.
Overriding only the measured scalar caps admitted an intact ordinary comparison.
The new declared file limit matches the measured inventory, and the 720 entry
limit retains room to report four ordinary extras. Rounding the measured read
minimum to the next 65,536 byte boundary gives the finite 31,784,960 byte allowance
with 23,564 bytes above that minimum. Manifest, member, chunk, report, path, link,
depth and stability protections are unchanged. Source and guide finalization can
change the source archive's size. Qualify the final frozen kit through its actual
included verifier before distribution.

The earlier PR84 Obscur explanation capacity record remains historical. It adds
one appearance script and four mechanism images to
the accepted artwork 0.28.0 preview. The composed route admits 693 declared
hashes and 719 file/directory entries, preserving room to diagnose four ordinary
extras. The first composed kit measured 694 regular files, 21 directories, a
71,666 byte manifest and 30,412,715 returned comparison bytes. The prior 29 MiB
read allowance refused that actual kit. One additional 65,536 byte chunk raises
the finite limit to 30,474,240 bytes. The 72,704 byte manifest cap and all member,
path, traversal, stability and report limits remain unchanged. These measurements
precede this final cap/guide correction. The final actual kit must pass the
ordinary comparison before distribution. Earlier capacity records remain historical.

The measured artwork 0.28.0 candidate retains Keyboard Companion 0.1.0 and the complete 0.27.0 SVG archive. Its finite allowances are:

| Limit | Value |
| --- | --- |
| Manifest | 72,704 bytes |
| Declared hashes | 688 |
| Expected or observed files and directories | 714, excluding the root |
| Each declared member | 8,388,608 bytes |
| Total returned read bytes, including both manifest reads | 30,408,704, or 29 MiB |
| Read chunk | At most 65,536 bytes |
| Complete stdout report, including LF newlines | 262,144 bytes |

The candidate from before the cap update measured 689 regular files and 21 directories, giving 710 entries and 688 declared hashes. Its manifest was 71,172 bytes. Declared payload was 29,551,085 bytes, and both manifest reads brought returned bytes to 29,693,429. Including EOF and final manifest admission requires at least 29,693,431 bytes. The largest member was the 2,906,268 byte current source archive.

The accepted keyboard verifier refused this actual kit at its earlier declaration limit. The additional retained archive also exceeds its aggregate read allowance. The new declaration limit matches the measured inventory, and the entry limit preserves room to diagnose four ordinary extras. A finite 29 MiB read allowance leaves room for source and guide finalization. Manifest, member, path, traversal, chunk, stability and report bounds are unchanged. These measurements precede the cap, test and guide updates. Qualify the final frozen artifact and portable consumer separately.

The earlier keyboard companion capacity record follows unchanged.

The measured keyboard companion 0.1.0 source candidate, retaining artwork 0.27.0,
uses the following finite allowances.

| Limit | Value |
| --- | --- |
| Manifest | 72,704 bytes |
| Declared hashes | 687 |
| Expected or observed files and directories | 713, excluding the root |
| Each declared member | 8,388,608 bytes |
| Total returned read bytes, including both manifest reads | 28,442,624 |
| Read chunk | At most 65,536 bytes |
| Complete stdout report, including LF newlines | 262,144 bytes |

The keyboard companion capacity baseline measured 688 regular files and 21
directories, giving 709 entries and 687 declared hashes. Its manifest was 71,057
bytes. Declared payload was 28,299,647 bytes, and both manifest reads brought
returned bytes to 28,370,704. The largest member was the 2,879,043 byte current
source archive. These measurements precede the cap, test and guide updates.
The finite read allowance adds 128 KiB to the former 27 MiB limit. The manifest
allowance adds 2 KiB, the declaration limit matches the new inventory and the
entry allowance retains room to diagnose four ordinary extras. Per member,
path, traversal, read chunk, stability and report rules are unchanged. Qualify
the final frozen source artifact and kit separately.

The first 0.27.0 capacity baseline measured 679 regular files and 19 directories,
giving 698 entries and 678 declared hashes. It retains the complete 0.26.0 SVG
archive beside the new collection and all earlier archives. Its manifest was
70,084 bytes, and the largest member was the 2,764,251 byte source archive.
Declared content and both manifest reads totaled 28,168,555 returned bytes.
Admission needed two additional bytes for EOF and final manifest reservation,
giving a minimum allowance of 28,168,557 bytes. That measured minimum exceeds
the former 26 MiB bound. The new finite aggregate allowance is 27 MiB, while
the manifest, per member, read chunk and report bounds remain unchanged. The
entry allowance retains room to report four extra files. These measurements
precede the cap, test and guide updates. Qualify the final frozen source artifact
and kit separately.

The first corrected 0.26.0 precommit candidate measured 678 regular files and
19 directories, giving 697 entries. It includes the current collection and all
25 preserved SVG archives. The limits retain room to report four extra entries.
Its 69,969 byte manifest exceeds the former 68 KiB limit, so the finite allowance
is 69 KiB. Declared content and both manifest reads totaled 26,846,251 returned
bytes. Admission also needs two bytes of headroom for EOF and final manifest
reservation, giving a minimum allowance of 26,846,253 bytes. Its aggregate bound
was 26 MiB. That reservation is distinct from returned data or the ZIP file size.
These measurements identify the first corrected precommit candidate. Qualify
the final source artifact and kit separately.

The accepted 0.25.0 main kit remains separate: 669 regular files, 668 hashes,
19 directories, 688 entries, a 69,069 byte manifest and 25,502,403 returned read
bytes. Its former 668 hash, 692 entry, 68 KiB manifest and 25 MiB read boundaries
remain covered as positive historical cases. Other path, member, chunk and
report limits remain in force.

It checks path metadata against opened regular file handles, repeats the bounded
inventory, and requires the final manifest bytes to equal the captured bytes.
Observations compare device, inode, mode, size, modification time and file
attributes, plus a platform specific timestamp. Windows uses `st_birthtime_ns`
when available and falls back to legacy `st_ctime_ns` when birth time is absent.
Windows path and handle observations can report different `ctime` values for an
unchanged file. Creation time keeps those observations comparable. Other
platforms continue comparing `st_ctime_ns` even when birth time is available.
Timestamp comparisons remain exact, with no rounding or tolerance. Creation time
is not a Windows metadata change timestamp, so a change reflected only in `ctime`
is outside that comparison.

The selected directory and everything inside it receive that complete comparison.
Folders above the selected directory are compared by kind, device, inode and mode
only. Other programs add and remove files in folders such as Downloads, Temp or
the user profile while a kit is checked. That changes the folder's times and
size without touching the kit, and the earlier complete comparison refused
intact kits on a busy Windows computer for that reason. A folder replaced at the
same path normally has a different identity and is still refused. Where a file
system reuses or does not report a stable identity, this ancestor check is
weaker.

Observed disappearance, replacement or compared metadata change makes the result
unverified. The content limits do not bound filesystem latency or guarantee a
simultaneous snapshot. Portable standard library observations cannot prevent an
adversary from swapping directories between checks, or detect every race when
metadata is restored or changes occur outside the observation window.

## What consistency establishes

A consistent result means that the directory matches its included declarations.
The manifest and verifier are not authenticated. Coordinated edits to files and
their declarations can pass. Stored source labels are not a verified Git identity.
The result establishes no origin, safety, signature, installation, font, native
compatibility or physical comfort claim.

Check the downloaded kit's external `portable-SHA256SUMS` separately when you
have a trusted reference. Its archive digest, the kit's included directory
manifest, the current source snapshot and the original versioned release describe
different objects. Keep those identities distinct.
