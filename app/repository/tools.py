from typing import List


async def get_paginated_data(model, page: int, limit: int, filter=None, order_by: List = None,
                             joinedload_with: List = None, join_with: List = None):
    return {
        'data': await model.paginate(page=page, limit=limit, filter=filter, order_by=order_by,
                                     joinedload_with=joinedload_with, join_with=join_with),
        'total': await model.count(filter=filter, join_with=join_with),
        'page': page,
        'limit': limit
    }
