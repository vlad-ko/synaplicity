"""What was wrong in #88, and what one pass does, in six lines each."""
from whole import *
# three statements that excuse each other in a circle, with nobody late
w=Whole([(('a',),(),('b',)),(('b',),(),('a',)),(('c',),('a',),())],[False]*3); print('a circle with nothing underneath:',{x:w.says(x) for x in 'abc'})
w=Whole([(('a',),(),('b',)),(('b',),(),('a',)),(('c',),('a',),()),(('a',),(),())],[False]*4); print('one plain fact added:            ',{x:w.says(x) for x in 'abc'})
# d rests on a late service, but has a second reason of its own
w=Whole([(('late',),(),()),(('d',),('late',),()),(('d',),('own',),()),(('own',),(),()),(('e',),('late',),())],[True]+[False]*4); print('with one service late:           ',{x:w.says(x) for x in('late','d','e')})
