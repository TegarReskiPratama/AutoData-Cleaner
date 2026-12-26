import unittest
from io import StringIO
import pandas as pd
from src.cleaner import CleanOptions, clean, read_csv, as_csv

class CleanerTests(unittest.TestCase):
    def setUp(self): self.df = pd.DataFrame({"name":[" a ","a",None,"b"],"value":[1.,1.,3.,None]})
    def test_original(self):
        original=self.df.copy(deep=True)
        clean(self.df); pd.testing.assert_frame_equal(self.df,original)
    def test_trim(self): self.assertEqual(clean(self.df)[0].iloc[0]["name"],"a")
    def test_duplicates(self): self.assertEqual(len(clean(self.df)[0]),3)
    def test_keep_duplicates(self): self.assertEqual(len(clean(self.df,CleanOptions(deduplicate=False))[0]),4)
    def test_drop(self): self.assertEqual(len(clean(self.df,CleanOptions(missing="drop"))[0]),1)
    def test_impute(self): self.assertEqual(int(clean(self.df,CleanOptions(missing="impute"))[0].isna().sum().sum()),0)
    def test_all_null(self): self.assertTrue(clean(pd.DataFrame({"x":[None]}),CleanOptions(missing="impute"))[0].x.isna().all())
    def test_normalize(self):
        result,_=clean(pd.DataFrame({"v":[10,20,30]}),CleanOptions(normalize=True))
        self.assertEqual(result.v.tolist(),[0,.5,1])
    def test_report(self): self.assertEqual(clean(self.df)[1]["rows_removed"],1)
    def test_csv(self): self.assertEqual(read_csv(StringIO("x\n1\n")).x[0],1)
    def test_csv_limit(self):
        with self.assertRaises(ValueError): read_csv(StringIO("x\n1\n2\n"),max_rows=1)
    def test_export(self): self.assertEqual(as_csv(pd.DataFrame({"x":[1]})),b"x\n1\n")

if __name__=="__main__": unittest.main()
