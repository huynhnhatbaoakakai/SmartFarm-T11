"""Đọc BACKTRACK trước. Sau phép gán, INFERENCE thu hẹp miền.
Nếu có miền rỗng, bỏ gán và phục hồi miền cũ trước khi thử giá trị khác.
record chỉ ghi bảng minh họa.
"""

from .backtracking import SELECT_UNASSIGNED_VARIABLE, ORDER_DOMAIN_VALUES

failure = None


def BACKTRACKING_SEARCH(csp):
    return BACKTRACK({}, csp)


def INFERENCE(csp, var, value, assignment):
    # Lưu miền cũ để khôi phục khi quay lui.
    inferences = {}
    for other, domain in csp.domains.items():
        if other in assignment:
            continue
        # Giữ lại giá trị của biến chưa gán còn phù hợp với phép gán hiện tại.
        remaining = [v for v in domain if csp.consistent(other, v, assignment)]
        if len(remaining) != len(domain):
            inferences[other] = domain
            csp.domains[other] = remaining
    return inferences


def BACKTRACK(assignment, csp):
    if len(assignment) == len(csp.domains):
        return assignment
    var = SELECT_UNASSIGNED_VARIABLE(csp, assignment)
    for value in ORDER_DOMAIN_VALUES(var, assignment, csp):
        if csp.consistent(var, value, assignment):
            assignment[var] = value
            inferences = INFERENCE(csp, var, value, assignment)
            # Chỉ cần một miền rỗng là biết trước nhánh này sẽ thất bại.
            if all(csp.domains.values()):
                csp.record(var, value, assignment, "Đi tiếp")
                result = BACKTRACK(assignment, csp)
                if result is not failure:
                    return result
            else:
                csp.record(var, value, assignment, "Miền rỗng")
            del assignment[var]
            # Hoàn tác cả miền, không chỉ phép gán như Backtracking cơ bản.
            csp.domains.update(inferences)
            csp.record(var, value, assignment, "Quay lui")
        else:
            csp.record(var, value, assignment, "Vi phạm")
    return failure
