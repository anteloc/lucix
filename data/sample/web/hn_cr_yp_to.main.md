There are some computer programs that claim to check every step in a proof. However, various "soundness bugs" have been reported that at least potentially allowed false statements to slip past these programs. In many cases, these bugs have been demonstrated to be exploitable.

The list at the bottom of this page links to what appear to be reports of soundness bugs for various important proof-checking programs, sorted in increasing order of the number of reports. This list includes many more soundness bugs for these programs than the bugs mentioned in 2026 Paulson and 2026 Stérin, and I don't think the list is missing any of the bugs mentioned there, but I've probably missed some reports. Please let me know about any corrections or additions.

Beware that this list doesn't include user-interface vulnerabilities. Those can have the same important effect of misleading a user as to what has been proven. See, e.g., 2016 Adams.

One standard path towards security is to minimize the complexity of the trusted computing base, which by definition is the part of the system that security reviewers need to check. From this perspective, HOL Light's proof-checking kernel is attractive because of its stability and simplicity, only 400 lines of code. But this size measurement doesn't say how carefully the HOL Light code has been reviewed, and doesn't say anything about the possibility of bugs in the underlying programming language.

Extra code can be *good* when it's test code.
A battery of tests tends to catch more bugs than a single test.
Running a proof through multiple proof-checking programs
(preferably each in its own isolated environment)
can save the day when there's a bug in one program,
and is particularly easy if the checkers take the same input language for writing proofs.
But it's not clear how effective this is at stopping attacks:
for example, sometimes bugs are
shared by multiple checkers.


The question
"Who watches the provers?"
is better answered by a proof saying that a checker works correctly.
A close translation of the inference rules in the HOL Light kernel,
except for the rules to introduce new definitions,
was already
proven in 2006
to generate only correct theorems.
That proof was also checked by HOL Light.
(For readers familiar with logic: of course this assumes a large cardinal;
V<sub>ω+ω</sub> is enough for HOL Light.
The same paper also has a variant of the proof that skips the large-cardinal assumption,
at the expense of omitting the axiom of infinity from the logic being proven.)

After more work, a clone of HOL Light called Candle was proven in 2022 to allow only proofs of correct theorems, as long as the CPU implements the instructions used in the Candle binary in the expected way. This proof is again computer-checked, this time in another proof-checking system, HOL4. There was also a computer-checked proof in 2022 of the correctness of a standalone proof checker for HOL proofs in OpenTheory format.

From a security perspective, it's still concerning to be relying on large proof-checking binaries, where the answer to why we're supposed to trust one binary is that the binary has supposedly been checked by another large proof-checking binary. I'd like to see more work on simplifying these binaries.

The bug links below are accompanied by links labeled <sup>🏛</sup> to the
Internet Archive Wayback Machine.

**HOL Light (default usage, not Candle).**
Reported soundness bugs:
19960328<sup>🏛</sup>
20030718<sup>🏛</sup>
20030901<sup>🏛</sup>

**Mizar (default usage, not mizar-rs).**
Reported soundness bugs:
20010625<sup>🏛</sup>
20030626<sup>🏛</sup>
20071226<sup>🏛</sup>
20230215<sup>🏛</sup>
20230227<sup>🏛</sup>
20230227-2<sup>🏛</sup>
20230227-3<sup>🏛</sup>

**Metamath (default usage, not mmverify.py).**
Reported soundness bugs:
20171231<sup>🏛</sup>
20190211<sup>🏛</sup>
20190909<sup>🏛</sup>
20210621<sup>🏛</sup>
20230801<sup>🏛</sup>
20240708<sup>🏛</sup>
20250620<sup>🏛</sup>
20250727<sup>🏛</sup>
20251121<sup>🏛</sup>

**Isabelle.**
Reported soundness bugs:
19930326<sup>🏛</sup>
19931122<sup>🏛</sup>
19950821<sup>🏛</sup>
19960627<sup>🏛</sup>
19991216<sup>🏛</sup>
20000708<sup>🏛</sup>
20030923<sup>🏛</sup>
20040823<sup>🏛</sup>
20060503<sup>🏛</sup>
20060512<sup>🏛</sup>
20140705<sup>🏛</sup>
20150824<sup>🏛</sup>
20161203<sup>🏛</sup>
20260116<sup>🏛</sup>
20260908<sup>🏛</sup>
20260910<sup>🏛</sup>
20261027<sup>🏛</sup>
20261105<sup>🏛</sup>

**Lean (default usage, not nanoda; `native_decide` excluded).**
Reported soundness bugs:
20170124<sup>🏛</sup>
20171217<sup>🏛</sup>
20180409<sup>🏛</sup>
20210131<sup>🏛</sup>
20210308<sup>🏛</sup>
20220225<sup>🏛</sup>
20220806<sup>🏛</sup>
20221018<sup>🏛</sup>
20230127<sup>🏛</sup>
20230227<sup>🏛</sup>
20231010<sup>🏛</sup>
20250423<sup>🏛</sup>
20250524<sup>🏛</sup>
20260104<sup>🏛</sup>
20260301<sup>🏛</sup>
20260722<sup>🏛</sup>
20260725<sup>🏛</sup>
20260731<sup>🏛</sup>
20260731-2<sup>🏛</sup>
20260818<sup>🏛</sup>
20260818-2<sup>🏛</sup>
20260819<sup>🏛</sup>
20260819-2<sup>🏛</sup>
20260920<sup>🏛</sup>
20261124<sup>🏛</sup>

**HOL98/HOL4.**
Reported soundness bugs:
19990603<sup>🏛</sup>
20011205<sup>🏛</sup>
20011221<sup>🏛</sup>
20020305<sup>🏛</sup>
20020523<sup>🏛</sup>
20030113<sup>🏛</sup>
20030721<sup>🏛</sup>
20041025<sup>🏛</sup>
20050426<sup>🏛</sup>
20061011<sup>🏛</sup>
20090617<sup>🏛</sup>
20241014<sup>🏛</sup>
20260301<sup>🏛</sup>
20260301-2<sup>🏛</sup>
20260301-3<sup>🏛</sup>
20260314<sup>🏛</sup>
20260324<sup>🏛</sup>
20260722<sup>🏛</sup>
20260722-2<sup>🏛</sup>
20260722-3<sup>🏛</sup>
20260723<sup>🏛</sup>
20260723-2<sup>🏛</sup>
20260724<sup>🏛</sup>
20260728<sup>🏛</sup>
20260819<sup>🏛</sup>
20260819-2<sup>🏛</sup>
20261011<sup>🏛</sup>

**Coq/Rocq.**
Reported soundness bugs:
19991208<sup>🏛</sup>
20010601<sup>🏛</sup>
20031028<sup>🏛</sup>
20070209<sup>🏛</sup>
20080514<sup>🏛</sup>
20081202<sup>🏛</sup>
20100210<sup>🏛</sup>
20100922<sup>🏛</sup>
20110726<sup>🏛</sup>
20111005<sup>🏛</sup>
20120209<sup>🏛</sup>
20131212<sup>🏛</sup>
20140115<sup>🏛</sup>
20140227<sup>🏛</sup>
20140410<sup>🏛</sup>
20150324<sup>🏛</sup>
20150630<sup>🏛</sup>
20150715<sup>🏛</sup>
20150906<sup>🏛</sup>
20150906-2<sup>🏛</sup>
20151122<sup>🏛</sup>
20160222<sup>🏛</sup>
20160519<sup>🏛</sup>
20160630<sup>🏛</sup>
20180131<sup>🏛</sup>
20180423<sup>🏛</sup>
20180526<sup>🏛</sup>
20180527<sup>🏛</sup>
20180604<sup>🏛</sup>
20180606<sup>🏛</sup>
20180828<sup>🏛</sup>
20181031<sup>🏛</sup>
20190102<sup>🏛</sup>
20190302<sup>🏛</sup>
20190406<sup>🏛</sup>
20190926<sup>🏛</sup>
20191015<sup>🏛</sup>
20191104<sup>🏛</sup>
20191123<sup>🏛</sup>
20191221<sup>🏛</sup>
20200118<sup>🏛</sup>
20200422<sup>🏛</sup>
20200603<sup>🏛</sup>
20200608<sup>🏛</sup>
20201109<sup>🏛</sup>
20201121<sup>🏛</sup>
20210219<sup>🏛</sup>
20210324<sup>🏛</sup>
20210513<sup>🏛</sup>
20211026<sup>🏛</sup>
20220321<sup>🏛</sup>
20220408<sup>🏛</sup>
20220530<sup>🏛</sup>
20221012<sup>🏛</sup>
20221012-2<sup>🏛</sup>
20221117<sup>🏛</sup>
20221117-2<sup>🏛</sup>
20221124<sup>🏛</sup>
20221207<sup>🏛</sup>
20230719<sup>🏛</sup>
20231213<sup>🏛</sup>
20240116<sup>🏛</sup>
20240206<sup>🏛</sup>
20240719<sup>🏛</sup>
20241121<sup>🏛</sup>
20250328<sup>🏛</sup>
20250403<sup>🏛</sup>
20250423<sup>🏛</sup>
20250423-2<sup>🏛</sup>
20250903<sup>🏛</sup>
20250903-2<sup>🏛</sup>
20260228<sup>🏛</sup>
20260228-2<sup>🏛</sup>
20260228-3<sup>🏛</sup>
20260302<sup>🏛</sup>
20260302-2<sup>🏛</sup>
20260302-3<sup>🏛</sup>
20260302-4<sup>🏛</sup>
20260302-5<sup>🏛</sup>
20260302-6<sup>🏛</sup>
20260302-7<sup>🏛</sup>
20260302-8<sup>🏛</sup>
20260310<sup>🏛</sup>
20260312<sup>🏛</sup>
20260321<sup>🏛</sup>
20260330<sup>🏛</sup>
20260428<sup>🏛</sup>
20260513<sup>🏛</sup>
20260513-2<sup>🏛</sup>
20260716<sup>🏛</sup>
20260818<sup>🏛</sup>
20260819<sup>🏛</sup>
20260820<sup>🏛</sup>
20260820-2<sup>🏛</sup>
20260820-3<sup>🏛</sup>
20260820-4<sup>🏛</sup>
20260820-5<sup>🏛</sup>
20260820-6<sup>🏛</sup>
20260820-7<sup>🏛</sup>
20260820-8<sup>🏛</sup>
20260820-9<sup>🏛</sup>
20260827<sup>🏛</sup>
20260909<sup>🏛</sup>
20260910<sup>🏛</sup>
20260919<sup>🏛</sup>
20261021<sup>🏛</sup>
20261025<sup>🏛</sup>
20261027<sup>🏛</sup>
20261027-2<sup>🏛</sup>
20261030<sup>🏛</sup>
20261104<sup>🏛</sup>
20261109<sup>🏛</sup>
20261109-2<sup>🏛</sup>
20261109-3<sup>🏛</sup>
20261109-4<sup>🏛</sup>
20261110<sup>🏛</sup>

Version 20261125 of the "False computer-checked proofs" page.