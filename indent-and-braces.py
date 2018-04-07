import sublime
import sublime_plugin


class ViewUtilities:
    @staticmethod
    def get_indentation_on_line(view, point):
        pt = view.line(point).begin()
        result = ''
        while True:
            c = view.substr(pt)
            if c == " " or c == "\t":
                pt += 1
                result += c
            else:
                break

        return result

    @staticmethod
    def is_region_start_at_line_end(view, region):
        return region.begin() == view.line(region.begin()).end()


class IndentAndBracesCommand(sublime_plugin.TextCommand):
    def run(self, edit, from_cursor=None, opening_brace='{', closing_brace='}'):
        view = self.view
        sel = view.sel()
        for r in tuple(reversed(sel)):
            start_at_end_of_line = ViewUtilities.is_region_start_at_line_end(view, r)
            if from_cursor is None:
                # from_cursor not set, determine it intelligently
                from_cursor = start_at_end_of_line

            region_end = view.line(r.end()).end()
            if view.classify(r.end()) & sublime.CLASS_LINE_START:
                region_end = r.end() - 1

            if from_cursor:
                region = sublime.Region(r.begin(), region_end)
            else:
                region = sublime.Region(view.line(r.begin()).begin(), region_end)

            indent = ViewUtilities.get_indentation_on_line(view, region.begin())
            if from_cursor and start_at_end_of_line:
                insert_start = opening_brace
            elif from_cursor and not start_at_end_of_line:
                insert_start = opening_brace + "\n" + indent
            else:
                insert_start = indent + opening_brace + "\n"
            insert_end = '\n' + indent + closing_brace

            view.insert(edit, region.begin(), insert_start)
            view.insert(edit, region.end() + len(insert_start), insert_end)

            indent_region = sublime.Region(region.begin() + len(insert_start) + 1, region.end() + len(insert_start))
            num_lines_indented = len(view.lines(indent_region))

            view.sel().clear()
            view.sel().add(indent_region)
            view.run_command('indent')

            sel.clear()
            settings = view.settings()
            if from_cursor:
                # Move cursor to beyond last brace
                pt = region.end() + len(insert_start) + len(insert_end) + num_lines_indented * (settings.get('tab_size') if settings.get('translate_tabs_to_spaces') else 1)
            else:
                pt = region.begin() + len(indent)
            sel.add(sublime.Region(pt, pt))
