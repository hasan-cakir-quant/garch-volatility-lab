// EF Core DbContext for the "Investing" SQL Server database.
// Exposes the Symbol and WeeklyData tables and configures their mapping (keys, columns, relationships).
// This class was scaffolded from an existing database (reverse engineered), hence the partial class + warning.
using System;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata;

#nullable disable

namespace GarchBacktest.Data
{
    public partial class InvestingContext : DbContext
    {
        public InvestingContext()
        {
        }

        public InvestingContext(DbContextOptions<InvestingContext> options)
            : base(options)
        {
        }

        public virtual DbSet<Symbol> Symbols { get; set; }
        public virtual DbSet<WeeklyDatum> WeeklyData { get; set; }

        protected override void OnConfiguring(DbContextOptionsBuilder optionsBuilder)
        {
            if (!optionsBuilder.IsConfigured)
            {
#warning To protect potentially sensitive information in your connection string, you should move it out of source code. You can avoid scaffolding the connection string by using the Name= syntax to read it from configuration - see https://go.microsoft.com/fwlink/?linkid=2131148. For more guidance on storing connection strings, see http://go.microsoft.com/fwlink/?LinkId=723263.
                optionsBuilder.UseSqlServer("Server=localhost\\SQLEXPRESS;Database=Investing;Trusted_Connection=True;");
            }
        }

        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            modelBuilder.HasAnnotation("Relational:Collation", "SQL_Latin1_General_CP1_CI_AS");

            // Symbol table: one row per tradable instrument, keyed by its ticker code.
            modelBuilder.Entity<Symbol>(entity =>
            {
                entity.HasKey(e => e.SymbolCode);

                entity.ToTable("Symbol");

                entity.Property(e => e.SymbolCode).HasMaxLength(10);

                entity.Property(e => e.Description).HasMaxLength(100);

                entity.Property(e => e.Industry)
                    .HasMaxLength(100)
                    .IsUnicode(false);

                entity.Property(e => e.Market)
                    .HasMaxLength(50)
                    .IsUnicode(false);

                entity.Property(e => e.SGarchLatestUpdate).HasColumnName("sGarchLatestUpdate");

                entity.Property(e => e.Sector)
                    .HasMaxLength(100)
                    .IsUnicode(false);
            });

            // WeeklyData table: one row per symbol per week (OHLC prices plus the GARCH(1,1) signal).
            modelBuilder.Entity<WeeklyDatum>(entity =>
            {
                entity.HasIndex(e => e.SymbolCode, "IX_DailyData_SymbolCode");

                entity.Property(e => e.Id).HasMaxLength(30);

                // Maps the SGarch11 property to the underlying "sGarch_1_1" database column.
                entity.Property(e => e.SGarch11).HasColumnName("sGarch_1_1");

                entity.Property(e => e.SymbolCode)
                    .IsRequired()
                    .HasMaxLength(10);

                entity.HasOne(d => d.SymbolCodeNavigation)
                    .WithMany(p => p.WeeklyData)
                    .HasForeignKey(d => d.SymbolCode)
                    .HasConstraintName("FK_DailyData_Symbol_SymbolCode");
            });

            OnModelCreatingPartial(modelBuilder);
        }

        partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
    }
}
