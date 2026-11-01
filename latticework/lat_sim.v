
module chip (io_0_17_0, io_6_33_1, io_0_12_0, io_33_14_1);
input io_0_17_0, io_6_33_1, io_0_12_0;
output io_33_14_1;

wire n3, n4, n6, n17, n22, n23, n24;
wire n25, n26, n27, n28, n29, n30, n33, n35, n38, n45;
wire n48, n49, n50, n51, n54, n55, n57, n59, n60, n61;
wire n62, n63, n64, n65, n66, n67, n68, n69, n77, n78;
wire n79, n80, n81, n82, n83, n84, n85, n86, n88, n89;
wire n90, n91, n92, n93, n94, n95, n96, n97, n98, n99;
wire n100, n101, n102, n103, n104, n105, n106, n107, n108, n109;
wire n110, n111, n112, n113, n114, n115, n116, n117, n118, n119;
wire open_0, open_1, open_2, open_3, open_4, open_5, open_6, open_7, n120, n121;
wire n122, n123, n124, n125, n126, n127, n128, n129, n130, n131;
wire n132, n133, n134, n135, n136, n137, n138, n139, n140, n141;
wire n142, n143, n144, n145, n146, n147, n148, n149, n150, n151;
wire n152, n153, n154, n155, n156, n157, n158, n159, n160, n161;
wire n162, n163, n164, n165, n166, n167, n168, n169, n170, n171;
wire n172, n173, n174, n175, n176, n177, n178, n179, n180, n181;
wire n182, n183, n184, n185, n186, n187, n188, n189, n190, n191;
wire n192, n193, n194, n195, n196, n197, n198, n199, n200, n201;
wire n202, n203, n204, n205, n206, n207, n208, n209, n210, n211;
wire n212, n213, n214, n215, n216, n217, n218, n219, n220, n221;
wire n222, n223, n224;
reg n7 = 0, n8 = 0, n9 = 0, n10 = 0, n11 = 0, n12 = 0, n13 = 0, n14 = 0, n15 = 0, n16 = 0;
reg n18 = 0, n19 = 0, n20 = 0, n21 = 0, n31 = 0, n32 = 0, n34 = 0, n36 = 0, n37 = 0, n39 = 0;
reg n40 = 0, n41 = 0, n42 = 0, n43 = 0, n44 = 0, n46 = 0, n47 = 0, n52 = 0, n53 = 0, n56 = 0;
reg n58 = 0, n70 = 0, n71 = 0, n72 = 0, n73 = 0, n74 = 0, n75 = 0, n76 = 0, io_33_14_1 = 0;
assign n135 = 1;
assign n148 = 1;

SB_RAM40_4K #(
  .READ_MODE(0),
  .WRITE_MODE(1),
  .INIT_0(256'h3d8aa2c9d704a07253407b4abe7a0ac2a685f88831650b9e8fbd6336c719944f),
  .INIT_1(256'h000000000000000000000000000000000000000000000000000000000000fca5),
  .INIT_2(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_3(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_4(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_5(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_6(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_7(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_8(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_9(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_A(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_B(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_C(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_D(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_E(256'h0000000000000000000000000000000000000000000000000000000000000000),
  .INIT_F(256'h0000000000000000000000000000000000000000000000000000000000000000)
) ram40_8_15 (
  .WADDR({1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0}),
  .RADDR({1'b0, 1'b0, 1'b0, 1'b0, 1'b0, n67, n90, n89, n91, n92, n85}),
  .MASK({1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0}),
  .WDATA({1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0}),
  .RDATA({n105, n106, n107, n108, n109, n110, n111, n112, n118, n113, n119, n114, n61, n116, n115, n117}),
  .WE(n28),
  .WCLKE(n4),
  .WCLK(n4),
  .RE(n28),
  .RCLKE(n28),
  .RCLK(io_0_17_0)
);

assign n134 = /* LUT    6 13  0 */ 1'b0;
assign n139 = /* LUT    4 15  3 */ 1'b0;
assign n147 = /* LUT    5 13  0 */ 1'b0;
assign n129 = /* LUT    5 12  6 */ n19;
assign n130 = /* LUT    7 13  0 */ n50;
assign n131 = /* LUT    5 14  6 */ n35;
assign n132 = /* LUT    7 15  6 */ (n110 ? (n34 ? 1'b0 : (n21 ? 1'b0 : !n116)) : (n34 ? !n21 : (n21 ? 1'b0 : !n116)));
assign n136 = /* LUT    5 10  2 */ n10;
assign n137 = /* LUT    6 15  3 */ (n65 ? (n95 ? n47 : (n102 ? n47 : 1'b0)) : n47);
assign n138 = /* LUT    5 13  7 */ !n53;
assign n140 = /* LUT    7 14  1 */ (n71 ? 1'b0 : n60);
assign n141 = /* LUT    7 16  7 */ (n63 ? !n106 : 1'b0);
assign n142 = /* LUT    6 13  2 */ (n78 ? !n46 : n46);
assign n143 = /* LUT    5 10  4 */ n7;
assign n144 = /* LUT    5 12  1 */ n15;
assign n145 = /* LUT    6 15  5 */ (n100 ? !n47 : (n96 ? (n103 ? !n47 : 1'b0) : !n47));
assign n149 = /* LUT    5 11  2 */ n20;
assign n150 = /* LUT    5 14  1 */ !n56;
assign n151 = /* LUT    7 11  4 */ n76;
assign n152 = /* LUT    7 14  3 */ (n58 ? (n60 ? (n59 ? n63 : 1'b0) : 1'b0) : 1'b0);
assign n153 = /* LUT    9 13  6 */ (n88 ? 1'b1 : n71);
assign n154 = /* LUT    6 13  4 */ (n80 ? !n32 : n32);
assign n155 = /* LUT    6 15  7 */ n28;
assign n156 = /* LUT    5 13  2 */ !n46;
assign n157 = /* LUT    5 11  4 */ (n16 ? !n15 : n15);
assign n158 = /* LUT    5 14  3 */ n49;
assign n159 = /* LUT    7 14  5 */ (n58 ? (n86 ? (n55 ? !io_6_33_1 : 1'b0) : !io_6_33_1) : (n86 ? (n55 ? !io_6_33_1 : 1'b0) : 1'b0));
assign n160 = /* LUT    6 10  1 */ n72;
assign n161 = /* LUT    6 11  0 */ n44;
assign n162 = /* LUT    6 13  6 */ (n82 ? !n52 : n52);
assign n163 = /* LUT    6 15  0 */ (n34 ? n21 : 1'b0);
assign n164 = /* LUT    5 13  4 */ !n32;
assign n165 = /* LUT    6 14  1 */ (n93 ? !n56 : n56);
assign n166 = /* LUT    5 11  6 */ n12;
assign n167 = /* LUT    5 14  5 */ !n21;
assign n168 = /* LUT    7 14  7 */ (n31 ? (n49 ? !io_6_33_1 : (io_6_33_1 ? 1'b0 : !n86)) : (n49 ? (io_6_33_1 ? 1'b0 : n86) : 1'b0));
assign n169 = /* LUT    6 11  2 */ n13;
assign n170 = /* LUT    5 10  1 */ n40;
assign n171 = /* LUT    6 15  2 */ (n61 ? n46 : (n45 ? 1'b0 : n46));
assign n172 = /* LUT    5 13  6 */ !n52;
assign n173 = /* LUT    6 14  3 */ n55;
assign n174 = /* LUT    7 14  0 */ (io_6_33_1 ? 1'b0 : (n32 ? (n48 ? 1'b1 : !n86) : (n48 ? n86 : 1'b0)));
assign n175 = /* LUT    7 15  1 */ (n34 ? (n109 ? 1'b0 : !n21) : 1'b0);
assign n176 = /* LUT    5 12  0 */ (n15 ? !io_0_12_0 : io_0_12_0);
assign n177 = /* LUT    6 15  4 */ (io_6_33_1 ? 1'b0 : n56);
assign n178 = /* LUT    7 10  5 */ n75;
assign n179 = /* LUT    5 14  0 */ 1'b1;
assign n180 = /* LUT    6 14  5 */ n51;
assign n181 = /* LUT    7 14  2 */ (n17 ? (n69 ? !n70 : 1'b0) : (n69 ? 1'b0 : !n70));
assign n182 = /* LUT    5 15  1 */ (n39 ? (n36 ? !n37 : 1'b0) : !n37);
assign n183 = /* LUT    7 15  3 */ (n99 ? (n63 ? (n104 ? n107 : 1'b0) : n104) : 1'b0);
assign n184 = /* LUT    6 15  6 */ (n98 ? (n97 ? 1'b1 : !n66) : (n97 ? !n68 : (n66 ? 1'b0 : !n68)));
assign n185 = /* LUT    5 13  1 */ (n35 ? !n33 : n33);
assign n186 = /* LUT    5 11  3 */ n11;
assign n187 = /* LUT    6 14  7 */ (n30 ? !n57 : 1'b0);
assign n188 = /* LUT    7 15  5 */ (n46 ? 1'b0 : (n115 ? 1'b1 : !n45));
assign n189 = /* LUT    7 16  4 */ (n105 ? (n118 ? 1'b0 : (n21 ? !n34 : 1'b0)) : (n118 ? (n21 ? n34 : 1'b0) : n21));
assign n190 = /* LUT    5 13  3 */ !n47;
assign n191 = /* LUT    6 14  0 */ (n84 ? !n58 : n58);
assign n192 = /* LUT    5 11  5 */ n41;
assign n193 = /* LUT    7 11  7 */ n74;
assign n194 = /* LUT    5 15  5 */ !n58;
assign n195 = /* LUT    5 14  7 */ !n34;
assign n196 = /* LUT    7 15  7 */ (n117 ? !n46 : (n46 ? 1'b0 : !n45));
assign n197 = /* LUT    5 10  0 */ n8;
assign n198 = /* LUT    7 16  6 */ (n111 ? (n34 ? 1'b1 : (n21 ? n119 : 1'b1)) : (n34 ? n21 : (n21 ? n119 : 1'b1)));
assign n199 = /* LUT    6 15  1 */ (n69 ? (n17 ? (io_6_33_1 ? n6 : 1'b0) : n6) : (n17 ? n6 : (io_6_33_1 ? n6 : 1'b0)));
assign n200 = /* LUT    6 13  1 */ (n34 ? 1'b0 : !n21);
assign n201 = /* LUT    7 10  2 */ n73;
assign n202 = /* LUT    5 13  5 */ !n31;
assign n203 = /* LUT   10 13  6 */ (n71 ? io_6_33_1 : 1'b1);
assign n204 = /* LUT    6 14  2 */ (n58 ? n32 : 1'b0);
assign n205 = /* LUT    7 11  0 */ n14;
assign n206 = /* LUT    7 15  0 */ (n112 ? (n34 ? 1'b1 : (n114 ? 1'b1 : !n21)) : (n34 ? n21 : (n114 ? 1'b1 : !n21)));
assign n207 = /* LUT    5 15  7 */ (n39 ? (n37 ? !n36 : n36) : (n37 ? n36 : 1'b0));
assign n208 = /* LUT    6 11  6 */ n42;
assign n209 = /* LUT    6 13  3 */ (n79 ? !n47 : n47);
assign n210 = /* LUT    5 11  0 */ n9;
assign n211 = /* LUT    6 14  4 */ (n47 ? n46 : 1'b0);
assign n212 = /* LUT    5 15  0 */ (n37 ? !n36 : n36);
assign n213 = /* LUT    5 14  2 */ (n62 ? (n39 ? 1'b0 : (n37 ? 1'b0 : !n36)) : 1'b0);
assign n214 = /* LUT    7 13  5 */ (io_6_33_1 ? 1'b1 : (n71 ? 1'b0 : n88));
assign n215 = /* LUT    7 15  2 */ (n113 ? n46 : (n21 ? (n46 ? n34 : 1'b0) : n46));
assign n216 = /* LUT    7 14  4 */ (n53 ? (n86 ? (n51 ? !io_6_33_1 : 1'b0) : !io_6_33_1) : (n86 ? (n51 ? !io_6_33_1 : 1'b0) : 1'b0));
assign n217 = /* LUT    6 13  5 */ (n81 ? !n31 : n31);
assign n218 = /* LUT    5 12  4 */ n18;
assign n219 = /* LUT    6 14  6 */ (n71 ? io_6_33_1 : (io_6_33_1 ? 1'b1 : n60));
assign n220 = /* LUT    5 14  4 */ n48;
assign n221 = /* LUT    7 15  4 */ (n63 ? (n108 ? (n94 ? n101 : 1'b0) : 1'b0) : (n94 ? n101 : 1'b0));
assign n222 = /* LUT    7 14  6 */ (io_6_33_1 ? 1'b0 : (n50 ? (n52 ? 1'b1 : n86) : (n52 ? !n86 : 1'b0)));
assign n223 = /* LUT    6 11  1 */ n43;
assign n224 = /* LUT    6 13  7 */ (n83 ? !n53 : n53);
assign n120 = /* CARRY  6 13  0 */ (1'b0 & n34) | ((1'b0 | n34) & n135);
assign n54  = /* CARRY  5 13  7 */ (n27 & 1'b0) | ((n27 | 1'b0) & n124);
assign n79  = /* CARRY  6 13  2 */ (1'b0 & n46) | ((1'b0 | n46) & n78);
assign n121 = /* CARRY  5 13  0 */ (1'b0 & n35) | ((1'b0 | n35) & n148);
assign n62  = /* CARRY  5 14  1 */ (1'b0 & n29) | ((1'b0 | n29) & n125);
assign n81  = /* CARRY  6 13  4 */ (n32 & 1'b0) | ((n32 | 1'b0) & n80);
assign n122 = /* CARRY  5 13  2 */ (n22 & 1'b0) | ((n22 | 1'b0) & n126);
assign n83  = /* CARRY  6 13  6 */ (1'b0 & n52) | ((1'b0 | n52) & n82);
assign n123 = /* CARRY  5 13  4 */ (n24 & n28) | ((n24 | n28) & n127);
assign n124 = /* CARRY  5 13  6 */ (n26 & 1'b0) | ((n26 | 1'b0) & n128);
assign n125 = /* CARRY  5 14  0 */ (n38 & n28) | ((n38 | n28) & n54);
assign n126 = /* CARRY  5 13  1 */ (n33 & 1'b0) | ((n33 | 1'b0) & n121);
assign n127 = /* CARRY  5 13  3 */ (1'b0 & n23) | ((1'b0 | n23) & n122);
assign n93  = /* CARRY  6 14  0 */ (n58 & 1'b0) | ((n58 | 1'b0) & n84);
assign n78  = /* CARRY  6 13  1 */ (1'b0 & n21) | ((1'b0 | n21) & n120);
assign n128 = /* CARRY  5 13  5 */ (1'b0 & n25) | ((1'b0 | n25) & n123);
assign n80  = /* CARRY  6 13  3 */ (1'b0 & n47) | ((1'b0 | n47) & n79);
assign n82  = /* CARRY  6 13  5 */ (n31 & 1'b0) | ((n31 | 1'b0) & n81);
assign n84  = /* CARRY  6 13  7 */ (n53 & 1'b0) | ((n53 | 1'b0) & n83);
/* FF  5 12  6 */ always @(posedge io_0_17_0) if (n3) n20 <= io_6_33_1 ? 1'b1 : n129;
/* FF  7 13  0 */ always @(posedge io_0_17_0) if (n6) n52 <= io_6_33_1 ? 1'b0 : n130;
/* FF  5 14  6 */ always @(posedge io_0_17_0) if (n6) n34 <= io_6_33_1 ? 1'b0 : n131;
/* FF  7 15  6 */ assign n100 = n132;
/* FF  6 13  0 */ assign n133 = n134;
/* FF  5 10  2 */ always @(posedge io_0_17_0) if (n3) n9 <= io_6_33_1 ? 1'b1 : n136;
/* FF  6 15  3 */ assign n66 = n137;
/* FF  5 13  7 */ assign n27 = n138;
/* FF  4 15  3 */ assign n4 = n139;
/* FF  7 14  1 */ assign n86 = n140;
/* FF  7 16  7 */ assign n103 = n141;
/* FF  6 13  2 */ always @(posedge io_0_17_0) if (n6) n46 <= io_6_33_1 ? 1'b0 : n142;
/* FF  5 10  4 */ always @(posedge io_0_17_0) if (n3) n10 <= io_6_33_1 ? 1'b0 : n143;
/* FF  5 12  1 */ always @(posedge io_0_17_0) if (n3) n18 <= io_6_33_1 ? 1'b1 : n144;
/* FF  6 15  5 */ assign n68 = n145;
/* FF  5 13  0 */ assign n146 = n147;
/* FF  5 11  2 */ always @(posedge io_0_17_0) if (n3) n12 <= io_6_33_1 ? 1'b1 : n149;
/* FF  5 14  1 */ assign n29 = n150;
/* FF  7 11  4 */ always @(posedge io_0_17_0) if (n3) n75 <= io_6_33_1 ? 1'b0 : n151;
/* FF  7 14  3 */ assign n88 = n152;
/* FF  9 13  6 */ always @(posedge io_0_17_0) if (1'b1) n71 <= io_6_33_1 ? 1'b0 : n153;
/* FF  6 13  4 */ assign n48 = n154;
/* FF  6 15  7 */ always @(posedge io_0_17_0) if (n64) n70 <= io_6_33_1 ? 1'b0 : n155;
/* FF  5 13  2 */ assign n22 = n156;
/* FF  5 11  4 */ always @(posedge io_0_17_0) if (n3) n14 <= io_6_33_1 ? 1'b1 : n157;
/* FF  5 14  3 */ always @(posedge io_0_17_0) if (n6) n31 <= io_6_33_1 ? 1'b0 : n158;
/* FF  7 14  5 */ assign n90 = n159;
/* FF  6 10  1 */ always @(posedge io_0_17_0) if (n3) n40 <= io_6_33_1 ? 1'b1 : n160;
/* FF  6 11  0 */ always @(posedge io_0_17_0) if (n3) n41 <= io_6_33_1 ? 1'b0 : n161;
/* FF  6 13  6 */ assign n50 = n162;
/* FF  6 15  0 */ assign n63 = n163;
/* FF  5 13  4 */ assign n24 = n164;
/* FF  6 14  1 */ always @(posedge io_0_17_0) if (n6) n56 <= io_6_33_1 ? 1'b0 : n165;
/* FF  5 11  6 */ always @(posedge io_0_17_0) if (n3) n16 <= io_6_33_1 ? 1'b1 : n166;
/* FF  5 14  5 */ assign n33 = n167;
/* FF  7 14  7 */ assign n92 = n168;
/* FF  6 11  2 */ always @(posedge io_0_17_0) if (n3) n43 <= io_6_33_1 ? 1'b1 : n169;
/* FF  5 10  1 */ always @(posedge io_0_17_0) if (n3) n8 <= io_6_33_1 ? 1'b0 : n170;
/* FF  6 15  2 */ assign n65 = n171;
/* FF  5 13  6 */ assign n26 = n172;
/* FF  6 14  3 */ always @(posedge io_0_17_0) if (n6) n58 <= io_6_33_1 ? 1'b0 : n173;
/* FF  7 14  0 */ assign n85 = n174;
/* FF  7 15  1 */ assign n95 = n175;
/* FF  5 12  0 */ assign n17 = n176;
/* FF  6 15  4 */ assign n67 = n177;
/* FF  7 10  5 */ always @(posedge io_0_17_0) if (n3) n73 <= io_6_33_1 ? 1'b1 : n178;
/* FF  5 14  0 */ assign n28 = n179;
/* FF  6 14  5 */ always @(posedge io_0_17_0) if (n6) n53 <= io_6_33_1 ? 1'b0 : n180;
/* FF  7 14  2 */ always @(posedge io_0_17_0) if (n77) io_33_14_1 <= io_6_33_1 ? 1'b0 : n181;
/* FF  5 15  1 */ always @(posedge io_0_17_0) if (n3) n37 <= io_6_33_1 ? 1'b0 : n182;
/* FF  7 15  3 */ assign n97 = n183;
/* FF  6 15  6 */ assign n69 = n184;
/* FF  5 13  1 */ always @(posedge io_0_17_0) if (n6) n21 <= io_6_33_1 ? 1'b0 : n185;
/* FF  5 11  3 */ always @(posedge io_0_17_0) if (n3) n13 <= io_6_33_1 ? 1'b0 : n186;
/* FF  6 14  7 */ assign n60 = n187;
/* FF  7 15  5 */ assign n99 = n188;
/* FF  7 16  4 */ assign n102 = n189;
/* FF  5 13  3 */ assign n23 = n190;
/* FF  6 14  0 */ assign n55 = n191;
/* FF  5 11  5 */ always @(posedge io_0_17_0) if (n3) n15 <= io_6_33_1 ? 1'b1 : n192;
/* FF  7 11  7 */ always @(posedge io_0_17_0) if (n3) n76 <= io_6_33_1 ? 1'b0 : n193;
/* FF  5 15  5 */ assign n38 = n194;
/* FF  5 14  7 */ assign n35 = n195;
/* FF  7 15  7 */ assign n101 = n196;
/* FF  5 10  0 */ always @(posedge io_0_17_0) if (n3) n7 <= io_6_33_1 ? 1'b1 : n197;
/* FF  7 16  6 */ assign n104 = n198;
/* FF  6 15  1 */ assign n64 = n199;
/* FF  6 13  1 */ assign n45 = n200;
/* FF  7 10  2 */ always @(posedge io_0_17_0) if (n3) n72 <= io_6_33_1 ? 1'b1 : n201;
/* FF  5 13  5 */ assign n25 = n202;
/* FF 10 13  6 */ assign n3 = n203;
/* FF  6 14  2 */ assign n57 = n204;
/* FF  7 11  0 */ always @(posedge io_0_17_0) if (n3) n74 <= io_6_33_1 ? 1'b0 : n205;
/* FF  7 15  0 */ assign n94 = n206;
/* FF  5 15  7 */ always @(posedge io_0_17_0) if (n3) n39 <= io_6_33_1 ? 1'b0 : n207;
/* FF  6 11  6 */ always @(posedge io_0_17_0) if (n3) n44 <= io_6_33_1 ? 1'b0 : n208;
/* FF  6 13  3 */ always @(posedge io_0_17_0) if (n6) n47 <= io_6_33_1 ? 1'b0 : n209;
/* FF  5 11  0 */ always @(posedge io_0_17_0) if (n3) n11 <= io_6_33_1 ? 1'b0 : n210;
/* FF  6 14  4 */ assign n59 = n211;
/* FF  5 15  0 */ always @(posedge io_0_17_0) if (n3) n36 <= io_6_33_1 ? 1'b0 : n212;
/* FF  5 14  2 */ assign n30 = n213;
/* FF  7 13  5 */ assign n77 = n214;
/* FF  7 15  2 */ assign n96 = n215;
/* FF  7 14  4 */ assign n89 = n216;
/* FF  6 13  5 */ assign n49 = n217;
/* FF  5 12  4 */ always @(posedge io_0_17_0) if (n3) n19 <= io_6_33_1 ? 1'b0 : n218;
/* FF  6 14  6 */ assign n6 = n219;
/* FF  5 14  4 */ always @(posedge io_0_17_0) if (n6) n32 <= io_6_33_1 ? 1'b0 : n220;
/* FF  7 15  4 */ assign n98 = n221;
/* FF  7 14  6 */ assign n91 = n222;
/* FF  6 11  1 */ always @(posedge io_0_17_0) if (n3) n42 <= io_6_33_1 ? 1'b0 : n223;
/* FF  6 13  7 */ assign n51 = n224;

endmodule

