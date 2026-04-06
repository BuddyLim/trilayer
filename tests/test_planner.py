from trilayer.models.graph import ExecutionGraph, GraphSpec, NodeSpec, NodeType
from trilayer.planner import Planner


class TestPlannerOutput:
    def test_returns_graph_spec(self, spec):
        assert isinstance(spec, GraphSpec)

    def test_topic_is_preserved(self, spec):
        assert spec.topic == "attention mechanisms in transformers"

    def test_three_nodes(self, spec):
        assert len(spec.nodes) == 3

    def test_two_edges(self, spec):
        assert len(spec.edges) == 2

    def test_node_ids_are_stable(self, spec):
        assert [n.id for n in spec.nodes] == ["search", "extract", "summarize"]

    def test_all_nodes_are_agent_type(self, spec):
        assert all(n.type == NodeType.AGENT for n in spec.nodes)

    def test_node_configs_have_role_and_description(self, spec):
        for node in spec.nodes:
            assert "role" in node.config
            assert "description" in node.config

    def test_edge_payload_types(self, spec):
        assert [e.payload_type for e in spec.edges] == ["SearchResult", "ExtractResult"]

    def test_edges_wire_correct_nodes(self, spec):
        e1, e2 = spec.edges
        assert e1.source_node_id == "search" and e1.target_node_id == "extract"
        assert e2.source_node_id == "extract" and e2.target_node_id == "summarize"

    def test_different_topics_produce_same_structure(self, planner):
        spec_a = planner.plan("topic A")
        spec_b = planner.plan("topic B")
        assert [n.id for n in spec_a.nodes] == [n.id for n in spec_b.nodes]
        assert spec_a.id != spec_b.id


class TestCloneIndependence:
    def test_returns_execution_graph(self, spec):
        assert isinstance(spec.clone_to_execution_graph(), ExecutionGraph)

    def test_spec_id_is_linked(self, spec):
        eg = spec.clone_to_execution_graph()
        assert eg.spec_id == spec.id

    def test_execution_graph_has_own_id(self, spec):
        eg = spec.clone_to_execution_graph()
        assert eg.id != spec.id

    def test_node_count_matches(self, spec):
        eg = spec.clone_to_execution_graph()
        assert len(eg.nodes) == len(spec.nodes)

    def test_edge_count_matches(self, spec):
        eg = spec.clone_to_execution_graph()
        assert len(eg.edges) == len(spec.edges)

    def test_mutating_node_config_does_not_affect_spec(self, spec):
        eg = spec.clone_to_execution_graph()
        eg.nodes[0].config["injected"] = "runtime_value"
        assert "injected" not in spec.nodes[0].config

    def test_appending_to_nodes_list_does_not_affect_spec(self, spec):
        eg = spec.clone_to_execution_graph()
        eg.nodes.append(NodeSpec(id="extra", type=NodeType.AGENT, config={}))
        assert len(spec.nodes) == 3

    def test_two_clones_are_independent(self, spec):
        eg1 = spec.clone_to_execution_graph()
        eg2 = spec.clone_to_execution_graph()
        eg1.nodes[0].config["mutated"] = True
        assert "mutated" not in eg2.nodes[0].config
