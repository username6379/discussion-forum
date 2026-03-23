from sqlalchemy import Select


def IN(model, query, field, value):
    return query.where(model.__table__.c[field].contains(value))


def GT(model, query, field, value):
    return query.where(model.__table__.c[field] > value)


def GTE(model, query, field, value):
    return query.where(model.__table__.c[field] >= value)


def LT(model, query, field, value):
    return query.where(model.__table__.c[field] < value)


def LTE(model, query, field, value):
    return query.where(model.__table__.c[field] <= value)


def EQ(model, query, field, value):
    return query.where(model.__table__.c[field] == value)


FILTERS_FUNCTIONS = (EQ, IN, GT, GTE, LT, LTE)


def apply_pagination(query, current_page):
    return query.offset((current_page - 1) * 30).limit(30)


def apply_filters(
        filter_schema: list[dict],
        filter_expressions: list[str],
        model,
        query: Select
):
    """
    filter_schema: a list of fields that can be used for filtration in format of dict {'name': field, 'type': type}.
    Example [{'name': 'title', 'type': str}, {'name': 'category', 'type': str}]

    filter expression - a string with following data filter_function_index.field_index.value
        filter_function_index - index of filter from FILTERS_FUNCTIONS
        field_index - index of field from "filter_schema" to which filter will apply
        value - value that will be used for filtration
    """
    for filter_expression in filter_expressions:
        _ = filter_expression.split('.', 2)

        if len(_) < 3:
            continue

        try:
            filter_function_index, field_index, value = int(_[0]), int(_[1]), ''.join(_[2:])
        except ValueError:
            # If first and second element weren't able to be casted into int
            continue

        if filter_function_index < 0 or filter_function_index >= len(FILTERS_FUNCTIONS):
            continue
        elif field_index < 0 or filter_function_index >= len(filter_schema):
            continue

        try:
            value = filter_schema[field_index]['type'](value)
        except Exception:
            continue

        query = FILTERS_FUNCTIONS[filter_function_index](model, query, filter_schema[field_index]['name'], value)

    return query


def set_update_values(query, data: dict):
    for field, value in data.values():
        if value:
            query.values(**{field: value})
    return query