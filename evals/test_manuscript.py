import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"dist/rda/skills/write-paper/scripts"))
from manuscript import audit

class Test(unittest.TestCase):
    def test_good(self):
        a=audit(r"""\begin{document}\citep[see][p.1]{a,b}\label{x}\eqref{x}
\bibitem[Q]{a}Text 10\% %\cite{missing}
\end{document}""",["@article{b,title={B}}"])
        self.assertFalse(any(a.values()))
    def test_errors(self):
        a=audit(r"\label{x}\label{x}\ref{z}\cite{a,b}\bibitem{b}\bibitem{b}\begin{a}\end{b}")
        self.assertEqual(a,dict(duplicate_labels=['x'],duplicate_entries=['b'],missing_refs=['z'],
                                missing_cites=['a'],environment_errors=['b']))
    def test_escaped(self):
        self.assertEqual(audit(r"\% \ref{a}\\% \ref{b}")["missing_refs"],["a"])
if __name__=="__main__":unittest.main()
