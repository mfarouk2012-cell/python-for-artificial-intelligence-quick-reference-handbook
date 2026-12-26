from desk import ask
from fixtures import RECORDED
print(RECORDED)
print(ask(branch="South") == RECORDED)
