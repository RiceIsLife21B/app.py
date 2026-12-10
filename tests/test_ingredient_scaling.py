import re
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / 'app.py'


class IngredientScalingTest(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP))
        self.app.session_state['authenticated'] = True
        self.app.run()
        self.assertFalse(self.app.exception)

    def click(self, label):
        {b.label: b for b in self.app.button}[label].click()
        self.app.run()
        self.assertFalse(self.app.exception)

    def scale(self, amount, anchor=None):
        if anchor is not None:
            self.app.selectbox[0].set_value(anchor)
        {i.label: i for i in self.app.text_input}['Target amount'].set_value(amount)
        self.click('Scale batch')

    def amounts(self) -> dict[str, str]:
        rows = [m.value for m in self.app.markdown if m.value.startswith('<div class="ingredient-row">')]
        amounts = {}
        for row in rows:
            match = re.search(r'ingredient-name">([^<]+)</span><span class="ingredient-amount">([^<]*)', row)
            assert match is not None, row
            amounts[match.group(1)] = match.group(2)
        return amounts

    def test_spicy_mayo_yield_guide_and_scaling(self):
        self.click('SAUCES + DRESSINGS')
        self.click('SPICY MAYO')
        self.assertNotIn('20 L Batch', {b.label for b in self.app.button})
        guide = [m.value for m in self.app.markdown if m.value.startswith('<div class="container-guide">')]
        self.assertEqual(len(guide), 1)
        self.assertIn('14,450 g of mayo makes 20 L of spicy mayo.', guide[0])
        steps = [m.value for m in self.app.markdown if m.value.startswith('<div class="step-block">')]
        self.assertEqual(len(steps), 2)
        self.assertIn('Dissolve sugar in lemon juice.', steps[0])
        self.assertIn('Whisk everything together.', steps[1])
        self.scale('80', anchor=2)
        self.assertEqual(self.amounts(), {'Mayo': '800 g', 'Gochujang Paste': '80 g', 'Sriracha': '80 g', 'Lemon Juice': '80 g', 'Sugar': '40 g', 'Hot Sauce': '54 g'})
        self.scale('20', anchor=4)
        self.assertEqual(self.amounts()['Mayo'], '400 g')
        self.scale('14450', anchor=0)
        self.assertEqual(self.amounts()['Mayo'], '14,450 g')
        self.assertEqual(self.amounts()['Sriracha'], '1,445 g')
        before_error = self.amounts()
        for amount in ('', '0', '-10', 'NaN', '2.9999'):
            self.scale(amount)
            self.assertTrue(self.app.error, amount)
            self.assertTrue(self.app.error[0].value.startswith(':red['))
            self.assertEqual(self.amounts(), before_error)
        self.click('Reset ingredient adjustment')
        self.assertEqual(self.amounts()['Mayo'], '400 g')
        self.scale('7225', anchor=0)
        self.click('SAUCES + DRESSINGS')
        self.click('SPICY MAYO')
        self.assertEqual(self.amounts()['Mayo'], '400 g')

    def test_hand_tuned_preset(self):
        self.click('SALADS + PICKLES')
        self.click('PICKLED DAIKON')
        self.click('4X')
        self.scale('2039')
        self.assertEqual(self.amounts(), {'Daikon': '2,039 g', 'Water': '1,223.5 g', 'Rice Vinegar': '815.5 g', 'White Sugar': '693.5 g', 'Kosher Salt': '51 g'})

    def test_custom_percentage_is_restored_by_reset(self):
        self.click('SAUCES + DRESSINGS')
        self.click('SPICY MAYO')
        {i.label: i for i in self.app.text_input}['Enter desired percentage'].set_value('0')
        self.click('Apply percentage')
        self.assertTrue(self.app.error[0].value.startswith(':red['))
        {i.label: i for i in self.app.text_input}['Enter desired percentage'].set_value('125')
        self.click('Apply percentage')
        self.assertEqual(self.amounts()['Mayo'], '500 g')
        self.scale('250', anchor=0)
        self.assertEqual(self.amounts()['Lemon Juice'], '25 g')
        self.click('Reset ingredient adjustment')
        self.assertEqual(self.amounts()['Mayo'], '500 g')

    def test_unmeasured_ingredient_is_not_an_anchor(self):
        self.click('MAINS + MARINADES')
        self.click('JAPANESE CURRY')
        self.assertFalse(any('Curry Powder' in option for option in self.app.selectbox[0].options))
        original = self.amounts()['Curry Powder']
        self.scale('3')
        self.assertEqual(self.amounts()['Curry Powder'], original)


if __name__ == '__main__':
    unittest.main()
