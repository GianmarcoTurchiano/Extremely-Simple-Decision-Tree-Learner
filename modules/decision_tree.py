import sys
from collections import defaultdict
from matplotlib import pyplot as plt 
from IPython.display import Markdown, display

Rows = list[dict[str, str]]

def _collect_unique_values_by_field(rows: Rows):
    unique_values_by_field: dict[str, set[str]] = defaultdict(set)

    for record in rows:
        for field_name, field_value in record.items():
            unique_values_by_field[field_name].add(field_value)

    return unique_values_by_field

def _split_rows(rows: Rows, field_name: str, field_value: str):
    matching_rows: Rows = []
    non_matching_rows: Rows = []

    for record in rows:
        if record.get(field_name) == field_value:
            matching_rows.append(record)
        else:
            non_matching_rows.append(record)

    return matching_rows, non_matching_rows

def _count_most_common_label_value(rows: Rows, label_field_name: str) -> tuple[int, str]:
    counts = defaultdict(int)

    for row in rows:
        label_field_value = row[label_field_name]
        counts[label_field_value] += 1

    most_common_label_value = None
    most_common_label_count = -1

    for val, count in counts.items():
        if count > most_common_label_count:
            most_common_label_count = count
            most_common_label_value = val

    return most_common_label_count, most_common_label_value

def _count_errors(rows: Rows, positive_rows_count: int):
    if positive_rows_count == -1:
        return sys.maxsize

    rows_count = len(rows)
    return rows_count - positive_rows_count

def _generate_decision_node_candidates(rows: Rows, label_field_name: str):
    node_candidates: list[dict] = []

    unique_values_by_field = _collect_unique_values_by_field(rows)
    unique_values_by_field.pop(label_field_name, None)

    for field_name, field_value_set in unique_values_by_field.items():        
        for field_value in field_value_set:
            matching_rows, non_matching_rows = _split_rows(rows, field_name, field_value)
            matching_most_common_label_count, matching_most_common_label = _count_most_common_label_value(matching_rows, label_field_name)
            non_matching_most_common_label_count, non_matching_most_common_label = _count_most_common_label_value(non_matching_rows, label_field_name)

            node_candidates.append({
                'pattern': {
                    'field_name': field_name,
                    'field_value': field_value
                },
                'splits': {
                    'matching': {
                        'rows': matching_rows,
                        'label': matching_most_common_label,
                        'count': matching_most_common_label_count,
                    },
                    'non_matching': {
                        'rows': non_matching_rows,
                        'label': non_matching_most_common_label,
                        'count': non_matching_most_common_label_count,
                    }
                }
            })

    return node_candidates

def _select_most_balancing_decision_node(node_candidates: list[dict]):
    balancing_scores = []

    for node_candidate in node_candidates:
        splits = node_candidate['splits']

        matching_split = splits['matching']
        non_matching_split = splits['non_matching']

        matching_rows = matching_split['rows']
        non_matching_rows = non_matching_split['rows']

        matching_most_common_label_count = matching_split['count']
        non_matching_most_common_label_count = non_matching_split['count']

        matching_errors_count = _count_errors(matching_rows, matching_most_common_label_count)
        non_matching_errors_count = _count_errors(non_matching_rows, non_matching_most_common_label_count)

        balancing_score = max(matching_errors_count, non_matching_errors_count)
        balancing_scores.append(balancing_score)

        node_candidate['splits']['matching']['errors'] = matching_errors_count
        node_candidate['splits']['non_matching']['errors'] = non_matching_errors_count

    most_balancing_score = min(balancing_scores)
    most_balancing_idx = balancing_scores.index(most_balancing_score)
    
    most_balancing_node_candidate = node_candidates[most_balancing_idx]
    most_balancing_node_candidate['score'] = most_balancing_score
    return most_balancing_node_candidate

def _find_most_balancing_decision_node(rows: Rows, label_field_name: str):
    node_candidates = _generate_decision_node_candidates(rows, label_field_name)
    most_balancing_node_candidate = _select_most_balancing_decision_node(node_candidates)
    return most_balancing_node_candidate

def _tick_label(count: int, conds: list[str], limit: int = 2) -> str:
    extra = len(conds) - limit
    lines = [str(count), *conds[:limit]]

    if extra > 0:
        lines.append(rf'$\mathit{{+{extra}\ more}}$')

    return '\n'.join(lines)

def _plot_balancing_scores(node_candidates: list[dict], max_conds: int = 2):
    if not node_candidates:
        return

    splits = node_candidates[0]['splits']
    matching_rows_count = len(splits['matching']['rows'])
    non_matching_rows_count = len(splits['non_matching']['rows'])
    rows_count = matching_rows_count + non_matching_rows_count

    valid_node_candidates = []
    
    for node_candidate in node_candidates:
        splits = node_candidate['splits']
        matching_split = splits['matching']
        non_matching_split = splits['non_matching']

        matching_rows = matching_split['rows']
        matching_rows_count = matching_split['count']
        non_matching_rows = non_matching_split['rows']
        non_matching_rows_count = non_matching_split['count']

        matching_errors = _count_errors(matching_rows, matching_rows_count)
        non_matching_errors = _count_errors(non_matching_rows, non_matching_rows_count)
        score = max(matching_errors, non_matching_errors)

        if score == sys.maxsize:
            continue

        pattern = node_candidate['pattern']
        field_name = pattern['field_name']
        field_value = pattern['field_value']
        condition = f'{field_name}={field_value}'
        row_count = len(matching_rows)

        valid_node_candidates.append((row_count, score, condition))

    if not valid_node_candidates:
        return

    valid_node_candidates.sort()

    grouped_conditions: dict[int, list[str]] = defaultdict(list)
    sorted_scores = []

    for row_count, score, condition in valid_node_candidates:
        grouped_conditions[row_count].append(condition)
        sorted_scores.append(score)

    unique_counts = set(grouped_conditions.keys())
    unique_counts.add(rows_count)
    ticks = sorted(unique_counts)
    num_ticks = len(ticks)

    x_pos = {}
    for idx, tick in enumerate(ticks):
        x_pos[tick] = idx

    x_vals = []
    for row_count, _, _ in valid_node_candidates:
        x_val = x_pos[row_count]
        x_vals.append(x_val)

    labels = []
    for tick in ticks:
        conditions = grouped_conditions.get(tick, [])
        label = _tick_label(tick, conditions, max_conds)
        labels.append(label)

    line_counts = []
    for label in labels:
        lines = label.splitlines()
        line_count = len(lines)
        line_counts.append(line_count)

    max_lines = max(line_counts)

    scaled_width = num_ticks * 1.4
    fig_width = max(6.5, scaled_width)
    line_offset = max_lines * 0.16
    fig_height = 3.6 + line_offset
    tick_positions = list(range(num_ticks))

    _, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.plot(x_vals, sorted_scores, marker='o')

    ax.set_xlabel('#Matching Rows')
    ax.set_ylabel('#Max Errors')
    ax.set_xticks(tick_positions)
    ax.set_xticklabels(labels, ha='center', fontsize=8)

    plt.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    plt.show()

def plot_and_split(rows: Rows, label_field_name: str):
    decision_node_candidates = _generate_decision_node_candidates(rows, label_field_name)
    most_balancing_decision_node = _select_most_balancing_decision_node(decision_node_candidates)
    _plot_balancing_scores(decision_node_candidates)
    return most_balancing_decision_node['splits']

def generate_function_text(decision_node: dict, function_name: str, depth: int = 1):
    SPACES_PER_INDENT = 4
    PARAMETER_NAME = 'features'
    INDENTATION = ' ' * SPACES_PER_INDENT

    indent = INDENTATION * depth

    if 'return' in decision_node:
        label = decision_node['return']
        return indent + f'return {label!r}'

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

def learn_decision_tree(rows: Rows, label_field_name: str, min_improvement: int = 1, parent_errors_count: int = sys.maxsize, parent_most_common_label: str = None):
    most_balancing_node = _find_most_balancing_decision_node(rows, label_field_name)

    balancing_score = most_balancing_node['score']
    improvement = parent_errors_count - balancing_score

    if improvement < min_improvement:
        return {
            'return': parent_most_common_label
        }

    splits = most_balancing_node['splits']

    matching_split = splits['matching']
    non_matching_split = splits['non_matching']

    matching_most_common_label = matching_split['label']
    non_matching_most_common_label = non_matching_split['label']

    matching_rows = matching_split['rows']
    non_matching_rows = non_matching_split['rows']

    matching_most_common_errors_count = matching_split['errors']
    non_matching_most_common_errors_count = non_matching_split['errors']

    return {
        'if': most_balancing_node['pattern'],
        'then': learn_decision_tree(matching_rows, label_field_name, min_improvement, matching_most_common_errors_count, matching_most_common_label),
        'else': learn_decision_tree(non_matching_rows, label_field_name, min_improvement, non_matching_most_common_errors_count, non_matching_most_common_label)
    }