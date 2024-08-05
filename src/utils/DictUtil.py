
def merge_dicts(dict1, dict2):
    merged_dict = dict1.copy()  # 创建 dict1 的副本
    for key, value in dict2.items():
        if key in merged_dict:
            continue
            # if conflict_strategy == 'overwrite':
            #     merged_dict[key] = value
            # elif conflict_strategy == 'combine':
            #     merged_dict[key] = (merged_dict[key], value)
            # 你可以添加更多冲突处理策略
        else:
            merged_dict[key] = value
    return merged_dict


def remove_keys_from_dict(main_dict, remove_dict):
    for key in remove_dict:
        if key in main_dict:
            del main_dict[key]