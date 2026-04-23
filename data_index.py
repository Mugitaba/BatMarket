import os
import json
from pathlib import Path
from file_extractor import check_or_make_dir_or_file
import all_supers


class DataIndex:
    def __init__(self, gz_file_path='data_files/unified_data'):
        self.gz_file_path = Path(gz_file_path)
        check_or_make_dir_or_file(str(self.gz_file_path), 'dir')

    def build_index(self):
        """Build unified JSON index from CSV files."""
        nums = [f'{n:02d}' for n in range(100)]

        for num in nums:
            temp_dict = {}
            global_unified_file = self.gz_file_path / f'unified_item_list_{num}.json'
            check_or_make_dir_or_file(str(global_unified_file), 'file')

            with open(global_unified_file, 'w', encoding='utf-8') as data_from_unified_file:
                for store in all_supers.all_supers_list:
                    code_and_name = {}
                    store_unified_file = Path('data_files') / store.name / f'unified_item_list_{num}.csv'

                    if not store_unified_file.exists():
                        continue

                    with open(store_unified_file, 'r', encoding='utf-8') as data_from_store_file:
                        list_of_lines_per_store = [line for line in
                                                   data_from_store_file.read().split('\n')][1:]

                        for item in list_of_lines_per_store:
                            if item:
                                broken_item = item.split(',')
                                if len(broken_item) >= 2:
                                    code_and_name[broken_item[0]] = broken_item[1]

                        for key, value in temp_dict.items():
                            if key in code_and_name:
                                value['names'].append(code_and_name[key])
                                value['stores'].append(store.name)
                                del code_and_name[key]

                        for key, value in code_and_name.items():
                            temp_dict[key] = {'names': [value], 'stores': [store.name]}

                data_from_unified_file.write(json.dumps(temp_dict or {}))

    def get_index_data(self, file_prefix='unified_item_list'):
        """Get all index data as a dict."""
        index_data = {}
        for file_path in self.gz_file_path.glob(f'{file_prefix}_*.json'):
            if file_path.stat().st_size > 0:
                with open(file_path, 'r', encoding='utf-8') as json_file:
                    index_data.update(json.load(json_file))
        return index_data