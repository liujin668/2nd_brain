package chi_pair_rm_pkg;
  import uvm_pkg::*;
  `include "uvm_macros.svh"

  // This is a monitor adapter type. These names are not CHI wire opcodes.
  // Publish one item per observed flit. Stamp both RN ports on a common clock.
  typedef enum {
    A_TXREQ_WRITE_UNIQUE,      // WriteUniquePtl or WriteUniqueFull
    A_RXRSP_DBID,              // DBIDResp or DBIDRespOrd
    A_RXRSP_COMP,              // Comp for A's write
    A_RXRSP_COMP_DBID,         // CompDBIDResp
    A_TXDAT_WRITE_DATA,        // NonCopyBackWrData
    B_TXREQ_READ_UNIQUE,       // ReadUnique
    B_RXDAT_COMP_DATA,         // CompData for B's read
    PAIR_UNSUPPORTED,          // retry, cancel, error, or unsupported flow
    OTHER_FLIT                // e.g. snoop, snoop response, or read CompAck
  } pair_flit_kind_e;

  typedef struct packed {
    pair_flit_kind_e kind;
    longint unsigned cycle;   // pin-level sampling cycle
    logic [63:0]     addr;    // valid on REQ
    logic [15:0]     src_id, tgt_id, txn_id, dbid;
    logic [511:0]    data;    // one 64-byte line per DAT flit
    logic [63:0]     be;      // write DAT byte enables
  } pair_flit_t;

  class chi_pair_rm extends uvm_subscriber #(pair_flit_t);
    `uvm_component_utils(chi_pair_rm)

    // One A write and one B read per test, both targeting this line.
    localparam logic [63:0] ADDR = 64'h1000;
    localparam logic [15:0] INITIAL_VALUE = 16'h0000;
    typedef enum {WR_REQ, WR_DBID, WR_COMP, WR_DAT, RD_REQ, RD_DAT} slot_e;
    local pair_flit_t sampled[slot_e];
    local bit invalid_trace;

    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction

    local function void remember(slot_e slot, pair_flit_t t);
      if (sampled.exists(slot)) begin
        invalid_trace = 1;
        `uvm_error("CHI_PAIR", $sformatf("Unexpected second %s", slot.name()))
        return;
      end
      sampled[slot] = t;
    endfunction

    virtual function void write(pair_flit_t t);
      case (t.kind)
        A_TXREQ_WRITE_UNIQUE: remember(WR_REQ, t);
        A_RXRSP_DBID:         remember(WR_DBID, t);
        A_RXRSP_COMP:         remember(WR_COMP, t);
        A_RXRSP_COMP_DBID: begin
          remember(WR_DBID, t);
          remember(WR_COMP, t);
        end
        A_TXDAT_WRITE_DATA:   remember(WR_DAT, t);
        B_TXREQ_READ_UNIQUE:  remember(RD_REQ, t);
        B_RXDAT_COMP_DATA:    remember(RD_DAT, t);
        OTHER_FLIT:           return;
        default: begin
          invalid_trace = 1;
          `uvm_error("CHI_PAIR", "Unsupported flit or unsuccessful transaction")
        end
      endcase
    endfunction

    virtual function void check_phase(uvm_phase phase);
      pair_flit_t w, grant, comp, wd, r, rd;
      logic [15:0] old_value, new_value, expected, actual;
      slot_e slot;
      super.check_phase(phase);

      // Evaluate after both monitors drain. Callback order across ports is irrelevant.
      slot = slot.first();
      do begin
        if (!sampled.exists(slot)) begin
          invalid_trace = 1;
          `uvm_error("CHI_PAIR", $sformatf("Missing %s", slot.name()))
        end
        slot = slot.next();
      end while (slot != slot.first());
      if (invalid_trace) return;

      w = sampled[WR_REQ];       r = sampled[RD_REQ];
      grant = sampled[WR_DBID];  comp = sampled[WR_COMP];
      wd = sampled[WR_DAT];      rd = sampled[RD_DAT];

      if (w.addr !== ADDR || r.addr !== ADDR) begin
        `uvm_error("CHI_PAIR", "Both requests must target 0x1000")
        return;
      end
      // A's DAT carries the allocated DBID in its TxnID field.
      if ($isunknown({w.src_id, w.txn_id, grant.dbid, grant.src_id, r.src_id, r.txn_id}) ||
          grant.txn_id !== w.txn_id || grant.tgt_id !== w.src_id ||
          comp.txn_id  !== w.txn_id || comp.tgt_id  !== w.src_id ||
          wd.txn_id !== grant.dbid  || wd.tgt_id !== grant.src_id || wd.src_id !== w.src_id ||
          rd.txn_id !== r.txn_id    || rd.tgt_id !== r.src_id) begin
        `uvm_error("CHI_PAIR", "REQ, RSP and DAT identifiers do not match")
        return;
      end
      if (wd.be[1:0] !== 2'b11 || $isunknown({wd.data[15:0], rd.data[15:0]})) begin
        `uvm_error("CHI_PAIR", "Need both written bytes enabled and known read/write data")
        return;
      end

      old_value = INITIAL_VALUE;
      new_value = wd.data[15:0];    // sampled A write data, independent of B
      actual    = rd.data[15:0];    // sampled B read data
      if (comp.cycle < rd.cycle) begin
        expected = new_value;      // normal allocating ReadUnique, same line
      end else if (rd.cycle < w.cycle) begin
        expected = old_value;      // read finished before A even issued its request
      end else begin
        if (actual !== old_value && actual !== new_value)
          `uvm_error("CHI_PAIR", $sformatf("Read %04h, outside {%04h, %04h}",
                                          actual, old_value, new_value))
        else
          `uvm_warning("CHI_PAIR_ORDER_UNRESOLVED",
                       "Read matches a candidate; this RM did not establish the order")
        return;
      end

      if (actual !== expected)
        `uvm_error("CHI_PAIR", $sformatf("addr=%h expected=%04h actual=%04h",
                                        ADDR, expected, actual))
      else
        `uvm_info("CHI_PAIR", $sformatf("addr=%h checked=%04h", ADDR, actual), UVM_LOW)
    endfunction
  endclass
endpackage
