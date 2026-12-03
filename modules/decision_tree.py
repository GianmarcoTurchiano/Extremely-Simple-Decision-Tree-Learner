import sys
from collections import defaultdict
from matplotlib import pyplot as plt 
from IPython.display import Markdown, display

Rows = list[dict[str, str]]
RowsSplit = tuple[Rows, Rows]

def _collect_unique_values_by_field(rows: Rows):
    unique_values_by_field: dict[str, set[str]] = defaultdict(set)

    for record in rows:
        for field_name, field_value in record.items():
            unique_values_by_field[field_name].add(field_value)

    return unique_values_by_field

def _count_misclassifications(rows: Rows, label_field_name: str):
    if not rows:
        return sys.maxsize

    label_counter = defaultdict(int)

    for record in rows:
        label_field_value = record[label_field_name]
        label_counter[label_field_value] += 1

    rows_count = len(rows)
    max_label_count = max(label_counter.values())

    return rows_count - max_label_count

def _count_split_misclassifications(matching_rows: Rows, non_matching_rows: Rows, label_field_name: str):
    matching_count = _count_misclassifications(matching_rows, label_field_name)
    non_matching_count = _count_misclassifications(non_matching_rows, label_field_name)
    return matching_count, non_matching_count

def _compute_conditions_balancing_score(rows: Rows, label_field_name: str):
    scores: list[int] = []
    field_names: list[str] = []
    field_values: list[str] = []
    rows_splits: list[RowsSplit] = []
    scores_splits: list[tuple[int, int]] = []

    unique_values_by_field = _collect_unique_values_by_field(rows)
    unique_values_by_field.pop(label_field_name, None)

    for field_name, field_value_set in unique_values_by_field.items():
        for field_value in field_value_set:
            rows_split = _split_rows(rows, field_name, field_value)
            scores_split = _count_split_misclassifications(*rows_split, label_field_name)
            score = max(*scores_split)
            
            scores.append(score)
            field_names.append(field_name)
            field_values.append(field_value)
            rows_splits.append(rows_split)
            scores_splits.append(scores_split)

    return scores, field_names, field_values, rows_splits, scores_splits

def _select_most_balancing_condition(scores: list[int], field_names: list[str], field_values: list[str], rows_splits: list[RowsSplit], scores_splits: list[tuple[int, int]]):
    best_score = min(scores)
    best_idx = scores.index(best_score)

    return {
        'score': best_score,
        'rows_split': rows_splits[best_idx],
        'scores_split': scores_splits[best_idx],
        'pattern': {
            'field_name': field_names[best_idx],
            'field_value': field_values[best_idx]
        }
    }

def _find_most_balancing_condition(rows: Rows, label_field_name: str):
    conditions_balancing_scores = _compute_conditions_balancing_score(rows, label_field_name)
    most_balancing_condition = _select_most_balancing_condition(*conditions_balancing_scores)
    return most_balancing_condition

def _split_rows(rows: Rows, field_name: str, field_value: str):
    matching_rows: Rows = []
    non_matching_rows: Rows = []

    for record in rows:
        if record.get(field_name) == field_value:
            matching_rows.append(record)
        else:
            non_matching_rows.append(record)

    return matching_rows, non_matching_rows

def _find_most_common_label_field_value(rows: Rows, label_name: str) -> str:
    counts = defaultdict(int)

    for row in rows:
        counts[row[label_name]] += 1

    best_label = rows[0][label_name]
    best_count = -1

    for val, count in counts.items():
        if count > best_count:
            best_count = count
            best_label = val

    return best_label

def _tick_label(count: int, conds: list[str], limit: int = 2) -> str:
    extra = len(conds) - limit
    lines = [str(count), *conds[:limit]]

    if extra > 0:
        lines.append(rf'$\mathit{{+{extra}\ more}}$')

    return '\n'.join(lines)

def _plot_balancing_scores(rows: Rows, scores: list[float], field_names: list[str], field_values: list[str], splits: list[RowsSplit], max_conds: int = 2):
    pos_counts = [len(matching_rows) for matching_rows, _ in splits]

    items = sorted(
        item for item in zip(pos_counts, scores, field_names, field_values)
        if item[1] != sys.maxsize
    )
    if not items:
        return

    counts, sorted_scores, names, vals = map(list, zip(*items))

    grouped: dict[int, list[str]] = defaultdict(list)
    
    for count, name, val in zip(counts, names, vals):
        grouped[count].append(f'{name}={val}')

    max_rows = len(rows)
    ticks = sorted({*grouped, max_rows})
    x_pos = {count: i for i, count in enumerate(ticks)}
    x_vals = [x_pos[count] for count in counts]
    labels = [_tick_label(count, grouped.get(count, []), max_conds) for count in ticks]

    max_lines = max(len(label.splitlines()) for label in labels)

    _, ax = plt.subplots(figsize=(max(6.5, len(ticks) * 1.4), 3.6 + max_lines * 0.16))
    ax.plot(x_vals, sorted_scores, marker='o')

    ax.set_xlabel('#Matching Rows')
    ax.set_ylabel('#Max Misclassifications')
    ax.set_xticks(range(len(ticks)))
    ax.set_xticklabels(labels, ha='center', fontsize=8)

    plt.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.show()

def plot_and_split(rows: Rows, label_field_name: str):
    scores, field_names, field_values, rows_splits, rows_scores = _compute_conditions_balancing_score(rows, label_field_name)
    _plot_balancing_scores(rows, scores, field_names, field_values, rows_splits, rows_scores)
    most_balancing_condition = _select_most_balancing_condition(scores, field_names, field_values, rows_splits)
    return most_balancing_condition['rows_split']

def generate_function_text(decision_node: dict, function_name='predict', depth: int = 1):
    SPACES_PER_INDENT = 4
    PARAMETER_NAME = 'features'
    INDENTATION = ' ' * SPACES_PER_INDENT

    indent = INDENTATION * depth

    if 'return' in decision_node:
        return indent + f'return {decision_node["return"]!r}'

    field_name = decision_node['if']['field_name']
    field_value = decision_node['if']['field_value']

    then_substring = generate_function_text(decision_node['then'], function_name, depth+1)
    else_substring = generate_function_text(decision_node['else'], function_name, depth+1)

    body = '\n'.join([
        indent + f'if {PARAMETER_NAME}.get({field_name!r}) == {field_value!r}:',
        then_substring,
        indent + f'else:',
        else_substring,
    ])

    if depth == 1:
        return f'def {function_name}(**{PARAMETER_NAME}):\n{body}'

    return body

def print_function_text(function_text: str):
    s = (
        '```python\n'
        f'{function_text}\n'
        '```'
    )

    display(Markdown(s))

def learn_decision_tree(rows: Rows, label_field_name: str, min_improvement: int = 1, previous_score: int = sys.maxsize):
    most_balancing_condition = _find_most_balancing_condition(rows, label_field_name)

    current_score = most_balancing_condition['score']
    improvement = previous_score - current_score

    if improvement < min_improvement:
        return {
            'return': _find_most_common_label_field_value(rows, label_field_name)
        }

    matching_rows, non_matching_rows = most_balancing_condition['rows_split']
    matching_rows_score, non_matching_rows_score = most_balancing_condition['scores_split']

    return {
        'if': most_balancing_condition['pattern'],
        'then': learn_decision_tree(matching_rows, label_field_name, min_improvement, matching_rows_score),
        'else': learn_decision_tree(non_matching_rows, label_field_name, min_improvement, non_matching_rows_score)
    }