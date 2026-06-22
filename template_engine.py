"""
INFY Nest AI - Template Engine
Simple but powerful Jinja2-like template engine using Python stdlib
"""

import re
import os
import html


class TemplateEngine:
    """A simple template engine supporting variables, loops, conditionals, includes"""

    def __init__(self, template_dir='templates'):
        self.template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), template_dir)
        self.cache = {}
        self.session_context = {}

    def _load_template(self, name):
        """Load template from file (always fresh - no cache in dev)"""
        filepath = os.path.join(self.template_dir, name)
        if not os.path.exists(filepath):
            return f"<!-- Template not found: {name} -->"
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return content

    def render(self, template_name, context=None):
        """Render a template with context"""
        if context is None:
            context = {}
        # Merge session context
        if self.session_context:
            context.update(self.session_context)
        template = self._load_template(template_name)
        return self._process(template, context)

    def _process(self, template, context):
        """Process template string with context"""
        # Handle extends
        template = self._handle_extends(template, context)
        # Handle includes
        template = self._handle_includes(template, context)
        # Handle for loops
        template = self._handle_for_loops(template, context)
        # Handle if/else conditionals
        template = self._handle_conditionals(template, context)
        # Handle variables
        template = self._handle_variables(template, context)
        return template


    def _handle_extends(self, template, context):
        """Handle template inheritance with {% extends 'base.html' %}"""
        extends_match = re.search(r'\{%\s*extends\s+[\'"](.+?)[\'"]\s*%\}', template)
        if not extends_match:
            return template

        parent_name = extends_match.group(1)
        parent = self._load_template(parent_name)

        # Extract blocks from child
        child_blocks = {}
        block_pattern = r'\{%\s*block\s+(\w+)\s*%\}(.*?)\{%\s*endblock\s*%\}'
        for match in re.finditer(block_pattern, template, re.DOTALL):
            child_blocks[match.group(1)] = match.group(2)

        # Replace blocks in parent
        def replace_block(match):
            block_name = match.group(1)
            default_content = match.group(2)
            return child_blocks.get(block_name, default_content)

        result = re.sub(block_pattern, replace_block, parent, flags=re.DOTALL)
        return result

    def _handle_includes(self, template, context):
        """Handle {% include 'partial.html' %}"""
        def replace_include(match):
            include_name = match.group(1)
            included = self._load_template(include_name)
            return self._process(included, context)

        return re.sub(r'\{%\s*include\s+[\'"](.+?)[\'"]\s*%\}', replace_include, template)

    def _handle_for_loops(self, template, context):
        """Handle {% for item in items %} ... {% endfor %}"""
        pattern = r'\{%\s*for\s+(\w+)\s+in\s+(\w+(?:\.\w+)*)\s*%\}(.*?)\{%\s*endfor\s*%\}'

        def replace_loop(match):
            var_name = match.group(1)
            list_name = match.group(2)
            loop_body = match.group(3)

            items = self._resolve_var(list_name, context)
            if not items:
                return ''

            result = []
            for i, item in enumerate(items):
                loop_context = dict(context)
                loop_context[var_name] = item
                loop_context['loop'] = {'index': i + 1, 'index0': i, 'first': i == 0, 'last': i == len(items) - 1}
                processed = self._handle_for_loops(loop_body, loop_context)
                processed = self._handle_conditionals(processed, loop_context)
                processed = self._handle_variables(processed, loop_context)
                result.append(processed)

            return ''.join(result)

        # Process nested loops from innermost to outermost
        prev = None
        while prev != template:
            prev = template
            template = re.sub(pattern, replace_loop, template, flags=re.DOTALL)

        return template


    def _handle_conditionals(self, template, context):
        """Handle {% if condition %} ... {% elif %} ... {% else %} ... {% endif %}"""
        # Simple if/else/endif
        pattern = r'\{%\s*if\s+(.+?)\s*%\}(.*?)(?:\{%\s*else\s*%\}(.*?))?\{%\s*endif\s*%\}'

        def replace_cond(match):
            condition = match.group(1)
            true_block = match.group(2)
            false_block = match.group(3) or ''

            if self._evaluate_condition(condition, context):
                result = self._handle_conditionals(true_block, context)
                return self._handle_variables(result, context)
            else:
                result = self._handle_conditionals(false_block, context)
                return self._handle_variables(result, context)

        prev = None
        while prev != template:
            prev = template
            template = re.sub(pattern, replace_cond, template, flags=re.DOTALL)

        return template

    def _evaluate_condition(self, condition, context):
        """Evaluate a simple condition"""
        condition = condition.strip()

        # Handle 'not' prefix
        if condition.startswith('not '):
            return not self._evaluate_condition(condition[4:], context)

        # Handle comparisons
        for op in ['==', '!=', '>=', '<=', '>', '<']:
            if op in condition:
                parts = condition.split(op, 1)
                left = self._resolve_value(parts[0].strip(), context)
                right = self._resolve_value(parts[1].strip(), context)
                try:
                    left_num = float(left) if left and str(left).replace('.', '').replace('-', '').isdigit() else left
                    right_num = float(right) if right and str(right).replace('.', '').replace('-', '').isdigit() else right
                    if isinstance(left_num, float) and isinstance(right_num, float):
                        left, right = left_num, right_num
                except (ValueError, TypeError):
                    pass

                if op == '==': return left == right
                if op == '!=': return left != right
                try:
                    if op == '>=': return left >= right
                    if op == '<=': return left <= right
                    if op == '>': return left > right
                    if op == '<': return left < right
                except TypeError:
                    return False

        # Handle 'and' / 'or'
        if ' and ' in condition:
            parts = condition.split(' and ', 1)
            return self._evaluate_condition(parts[0], context) and self._evaluate_condition(parts[1], context)
        if ' or ' in condition:
            parts = condition.split(' or ', 1)
            return self._evaluate_condition(parts[0], context) or self._evaluate_condition(parts[1], context)

        # Simple truthiness check
        value = self._resolve_var(condition, context)
        return bool(value)

    def _resolve_value(self, expr, context):
        """Resolve a value - either a literal or a variable"""
        expr = expr.strip()
        # String literal
        if (expr.startswith("'") and expr.endswith("'")) or (expr.startswith('"') and expr.endswith('"')):
            return expr[1:-1]
        # Number literal
        if expr.replace('.', '').replace('-', '').isdigit():
            return float(expr) if '.' in expr else int(expr)
        # Variable
        return self._resolve_var(expr, context)


    def _handle_variables(self, template, context):
        """Handle {{ variable }} and {{ variable|filter }}"""
        def replace_var(match):
            expr = match.group(1).strip()

            # Handle filters
            if '|' in expr:
                parts = expr.split('|')
                var_name = parts[0].strip()
                filters = [f.strip() for f in parts[1:]]
                value = self._resolve_var(var_name, context)
                for f in filters:
                    value = self._apply_filter(value, f)
                return str(value) if value is not None else ''

            value = self._resolve_var(expr, context)
            if value is None:
                return ''
            return str(value)

        return re.sub(r'\{\{\s*(.+?)\s*\}\}', replace_var, template)

    def _resolve_var(self, name, context):
        """Resolve a dotted variable name from context"""
        if not name:
            return None

        parts = name.split('.')
        value = context

        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            elif hasattr(value, part):
                value = getattr(value, part)
            else:
                # Try array index
                try:
                    idx = int(part)
                    value = value[idx]
                except (ValueError, IndexError, TypeError):
                    return None
            if value is None:
                return None

        return value

    def _apply_filter(self, value, filter_name):
        """Apply a template filter"""
        if filter_name == 'title':
            return str(value).title() if value else ''
        elif filter_name == 'upper':
            return str(value).upper() if value else ''
        elif filter_name == 'lower':
            return str(value).lower() if value else ''
        elif filter_name == 'capitalize':
            return str(value).capitalize() if value else ''
        elif filter_name == 'length':
            return len(value) if value else 0
        elif filter_name == 'default':
            return value if value else ''
        elif filter_name == 'int':
            try:
                return int(float(value))
            except (ValueError, TypeError):
                return 0
        elif filter_name == 'float':
            try:
                return float(value)
            except (ValueError, TypeError):
                return 0.0
        elif filter_name == 'comma':
            try:
                return f"{float(value):,.0f}"
            except (ValueError, TypeError):
                return str(value) if value else ''
        elif filter_name == 'currency':
            try:
                val = float(value)
                if val >= 10000000:  # 1 Crore
                    return f"{val/10000000:.2f} Cr"
                elif val >= 100000:  # 1 Lakh
                    return f"{val/100000:.2f} L"
                else:
                    return f"{val:,.0f}"
            except (ValueError, TypeError):
                return str(value) if value else ''
        elif filter_name == 'escape':
            return html.escape(str(value)) if value else ''
        elif filter_name == 'safe':
            return value
        return value


# Global template engine instance
engine = TemplateEngine()
